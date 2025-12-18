#!/usr/bin/env python3
"""
Machine Learning-Based Network Performance Analysis
Advanced ML pipeline for performance prediction, anomaly detection,
and optimal parameter recommendation.

Features:
- Performance prediction models (regression)
- Anomaly detection for network issues
- Optimal parameter recommendation
- Feature importance analysis
- Model interpretability
- Automated model selection and validation
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional, NamedTuple
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    IsolationForest,
)
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
from sklearn.feature_selection import SelectKBest, f_regression, mutual_info_regression
from sklearn.pipeline import Pipeline
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from scipy import stats
from scipy.spatial.distance import mahalanobis
import joblib
import json
from datetime import datetime
import warnings

warnings.filterwarnings("ignore")

# Set style
plt.style.use("seaborn-v0_8")
sns.set_palette("husl")


class MLPerformanceAnalyzer:
    def __init__(self, data_path: Optional[str] = None):
        self.data_path = Path(data_path) if data_path else None
        self.models = {}
        self.scalers = {}
        self.feature_selectors = {}
        self.anomaly_detectors = {}
        self.model_performance = {}
        self.feature_importance = {}
        self.predictions = {}

        # Model configurations
        self.model_configs = {
            "RandomForest": {
                "model": RandomForestRegressor(random_state=42),
                "params": {
                    "n_estimators": [50, 100, 200],
                    "max_depth": [None, 10, 20, 30],
                    "min_samples_split": [2, 5, 10],
                    "min_samples_leaf": [1, 2, 4],
                },
            },
            "GradientBoosting": {
                "model": GradientBoostingRegressor(random_state=42),
                "params": {
                    "n_estimators": [50, 100, 200],
                    "learning_rate": [0.01, 0.1, 0.2],
                    "max_depth": [3, 5, 7],
                    "subsample": [0.8, 0.9, 1.0],
                },
            },
            "SVR": {
                "model": SVR(),
                "params": {
                    "kernel": ["rbf", "linear", "poly"],
                    "C": [0.1, 1, 10, 100],
                    "gamma": ["scale", "auto", 0.001, 0.01, 0.1],
                },
            },
            "NeuralNetwork": {
                "model": MLPRegressor(random_state=42, max_iter=1000),
                "params": {
                    "hidden_layer_sizes": [(50,), (100,), (50, 50), (100, 50)],
                    "activation": ["relu", "tanh"],
                    "alpha": [0.0001, 0.001, 0.01],
                    "learning_rate": ["constant", "adaptive"],
                },
            },
        }

    def load_data(self, data_path: Optional[str] = None) -> pd.DataFrame:
        """Load and preprocess experimental data."""
        if data_path:
            self.data_path = Path(data_path)

        if not self.data_path or not self.data_path.exists():
            # Generate synthetic data for demonstration
            print("No data file provided, generating synthetic dataset...")
            return self._generate_synthetic_data()

        # Load CSV data
        df = pd.read_csv(self.data_path)

        # Handle missing values
        df = df.fillna(df.mean(numeric_only=True))

        # Convert categorical variables
        categorical_cols = df.select_dtypes(include=["object"]).columns
        df = pd.get_dummies(df, columns=categorical_cols, drop_first=True)

        print(f"Loaded dataset with {len(df)} samples and {len(df.columns)} features")
        return df

    def _generate_synthetic_data(self, n_samples: int = 1000) -> pd.DataFrame:
        """Generate synthetic network performance data for testing."""
        np.random.seed(42)

        # Generate network parameters
        speeds = np.random.uniform(0, 25, n_samples)
        node_counts = np.random.choice([10, 15, 20, 25], n_samples)
        pause_times = np.random.uniform(0, 5, n_samples)
        flow_counts = np.random.choice([3, 5, 8, 12], n_samples)
        packet_rates = np.random.choice([1, 4, 8, 16], n_samples)

        # Generate realistic performance metrics with correlations
        # PDR decreases with speed, increases with lower node count
        base_pdr = 0.95
        speed_effect = -0.015 * speeds
        node_effect = -0.005 * (node_counts - 15)
        pdr_noise = np.random.normal(0, 0.05, n_samples)
        avg_pdr = np.clip(base_pdr + speed_effect + node_effect + pdr_noise, 0.1, 0.99)

        # Delay increases with speed and flow count
        base_delay = 50
        speed_delay_effect = 3 * speeds
        flow_delay_effect = 5 * (flow_counts - 3)
        delay_noise = np.random.normal(0, 20, n_samples)
        avg_delay = base_delay + speed_delay_effect + flow_delay_effect + delay_noise

        # Throughput affected by PDR and packet rate
        base_throughput = 400
        pdr_throughput_effect = 200 * avg_pdr
        rate_effect = 10 * packet_rates
        throughput_noise = np.random.normal(0, 50, n_samples)
        throughput = base_throughput * avg_pdr + rate_effect + throughput_noise

        # Jitter correlates with delay
        avg_jitter = 0.2 * avg_delay + np.random.normal(0, 10, n_samples)

        # Routing overhead increases with mobility
        routing_overhead = 0.1 + 0.01 * speeds + np.random.normal(0, 0.05, n_samples)

        # Create DataFrame
        data = {
            "speed": speeds,
            "node_count": node_counts,
            "pause_time": pause_times,
            "flow_count": flow_counts,
            "packet_rate": packet_rates,
            "avg_pdr": avg_pdr,
            "avg_delay": avg_delay,
            "throughput": throughput,
            "avg_jitter": avg_jitter,
            "routing_overhead": routing_overhead,
            "mac_efficiency": 0.85
            + 0.1 * avg_pdr
            + np.random.normal(0, 0.05, n_samples),
            "route_discovery_time": 30
            + 2 * speeds
            + np.random.normal(0, 10, n_samples),
            "energy_consumption": 200 + 5 * speeds + np.random.normal(0, 50, n_samples),
        }

        df = pd.DataFrame(data)
        print(f"Generated synthetic dataset with {len(df)} samples")
        return df

    def build_prediction_models(
        self, df: pd.DataFrame, target_metrics: Optional[List[str]] = None
    ):
        """Build predictive models for network performance metrics."""
        if target_metrics is None:
            target_metrics = ["avg_pdr", "avg_delay", "throughput", "avg_jitter"]

        # Prepare features (exclude target metrics)
        feature_cols = [col for col in df.columns if col not in target_metrics]
        X = df[feature_cols]
        X = X.fillna(X.mean())

        print(f"Building models for {len(target_metrics)} performance metrics...")
        print(f"Using {len(feature_cols)} features: {feature_cols}")

        for target in target_metrics:
            if target not in df.columns:
                print(f"Warning: Target metric '{target}' not found in data")
                continue

            print(f"\nBuilding model for {target}...")

            y = df[target].fillna(df[target].mean())

            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)

            # Feature selection
            selector = SelectKBest(
                score_func=f_regression, k=min(10, len(feature_cols))
            )
            X_train_selected = selector.fit_transform(X_train_scaled, y_train)
            X_test_selected = selector.transform(X_test_scaled)

            selected_features = [
                feature_cols[i] for i in selector.get_support(indices=True)
            ]
            print(f"Selected features: {selected_features}")

            # Model selection and training
            best_model = None
            best_score = -np.inf
            best_model_name = ""

            for model_name, config in self.model_configs.items():
                try:
                    print(f"  Training {model_name}...")

                    # Grid search for hyperparameter tuning
                    grid_search = GridSearchCV(
                        config["model"], config["params"], cv=5, scoring="r2", n_jobs=-1
                    )

                    grid_search.fit(X_train_selected, y_train)

                    if grid_search.best_score_ > best_score:
                        best_score = grid_search.best_score_
                        best_model = grid_search.best_estimator_
                        best_model_name = model_name

                    print(f"    Best CV R²: {grid_search.best_score_:.3f}")

                except Exception as e:
                    print(f"    Error training {model_name}: {e}")
                    continue

            if best_model is None:
                print(f"  No suitable model found for {target}")
                continue

            # Evaluate best model
            y_pred = best_model.predict(X_test_selected)
            r2 = r2_score(y_test, y_pred)
            mse = mean_squared_error(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)

            print(f"  Best model: {best_model_name}")
            print(f"  Test R²: {r2:.3f}")
            print(f"  Test MSE: {mse:.3f}")
            print(f"  Test MAE: {mae:.3f}")

            # Store model and metadata
            self.models[target] = best_model
            self.scalers[target] = scaler
            self.feature_selectors[target] = selector

            self.model_performance[target] = {
                "model_name": best_model_name,
                "r2_score": r2,
                "mse": mse,
                "mae": mae,
                "cv_score": best_score,
                "selected_features": selected_features,
            }

            # Feature importance (if available)
            if hasattr(best_model, "feature_importances_"):
                self.feature_importance[target] = dict(
                    zip(selected_features, best_model.feature_importances_)
                )
            elif hasattr(best_model, "coef_"):
                self.feature_importance[target] = dict(
                    zip(selected_features, np.abs(best_model.coef_))
                )

    def detect_anomalies(self, df: pd.DataFrame, contamination: float = 0.1):
        """Detect anomalous network behavior using unsupervised methods."""
        print("Detecting network performance anomalies...")

        # Prepare data
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        X = df[numeric_cols].fillna(df[numeric_cols].mean())

        # Scale data
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # Isolation Forest for anomaly detection
        iso_forest = IsolationForest(
            contamination=contamination, random_state=42, n_estimators=100
        )

        # Fit and predict
        anomaly_scores = iso_forest.fit_predict(X_scaled)
        anomaly_scores_continuous = iso_forest.score_samples(X_scaled)

        # Store results
        self.anomaly_detectors["isolation_forest"] = iso_forest

        # Add anomaly information to dataframe
        df_anomalies = df.copy()
        df_anomalies["anomaly_score"] = anomaly_scores_continuous
        df_anomalies["is_anomaly"] = anomaly_scores == -1

        # Statistical outlier detection
        mahalanobis_distances = self._compute_mahalanobis_distances(X_scaled)
        threshold = np.percentile(mahalanobis_distances, (1 - contamination) * 100)

        df_anomalies["mahalanobis_distance"] = mahalanobis_distances
        df_anomalies["statistical_anomaly"] = mahalanobis_distances > threshold

        # Z-score based detection
        z_scores = np.abs(stats.zscore(X_scaled))
        df_anomalies["max_z_score"] = np.max(z_scores, axis=1)
        df_anomalies["z_score_anomaly"] = df_anomalies["max_z_score"] > 3

        anomaly_summary = {
            "total_samples": len(df),
            "anomalies_detected_if": (anomaly_scores == -1).sum(),
            "anomalies_detected_mahalanobis": (mahalanobis_distances > threshold).sum(),
            "anomalies_detected_zscore": (df_anomalies["z_score_anomaly"]).sum(),
            "contamination_rate": contamination,
        }

        print(f"Anomaly detection completed:")
        print(f"  Total samples: {anomaly_summary['total_samples']}")
        print(
            f"  Anomalies (Isolation Forest): {anomaly_summary['anomalies_detected_if']}"
        )
        print(
            f"  Anomalies (Mahalanobis): {anomaly_summary['anomalies_detected_mahalanobis']}"
        )
        print(f"  Anomalies (Z-score): {anomaly_summary['anomalies_detected_zscore']}")

        return df_anomalies, anomaly_summary

    def _compute_mahalanobis_distances(self, X: np.ndarray) -> np.ndarray:
        """Compute Mahalanobis distances for multivariate outlier detection."""
        # Compute covariance matrix
        cov = np.cov(X.T)

        # Handle singular matrix
        if np.linalg.det(cov) == 0:
            # Add small regularization
            cov += np.eye(cov.shape[0]) * 1e-6

        # Compute inverse covariance
        cov_inv = np.linalg.inv(cov)

        # Compute mean
        mean = np.mean(X, axis=0)

        # Compute Mahalanobis distances
        distances = []
        for i in range(len(X)):
            diff = X[i] - mean
            distance = np.sqrt(diff.T @ cov_inv @ diff)
            distances.append(distance)

        return np.array(distances)

    def optimize_parameters(
        self,
        df: pd.DataFrame,
        target_metric: str = "avg_pdr",
        constraints: Optional[Dict[str, Tuple[float, float]]] = None,
    ) -> Dict[str, Any]:
        """Find optimal network parameters for best performance."""
        print(f"Finding optimal parameters for {target_metric}...")

        if target_metric not in self.models:
            print(f"No model available for {target_metric}")
            return {}

        model = self.models[target_metric]
        scaler = self.scalers[target_metric]
        selector = self.feature_selectors[target_metric]

        # Define parameter ranges for optimization
        param_ranges = {
            "speed": (0, 25),
            "node_count": (10, 25),
            "pause_time": (0, 5),
            "flow_count": (3, 12),
            "packet_rate": (1, 16),
        }

        if constraints:
            param_ranges.update(constraints)

        # Generate parameter combinations
        n_samples = 10000
        param_samples = {}
        for param, (min_val, max_val) in param_ranges.items():
            if param in df.columns:
                param_samples[param] = np.random.uniform(min_val, max_val, n_samples)
            else:
                param_samples[param] = np.full(
                    n_samples, np.mean(df.select_dtypes(include=[np.number]).mean())
                )

        # Create parameter matrix
        param_matrix = np.column_stack(
            [param_samples[param] for param in param_ranges.keys()]
        )

        # Scale and select features
        param_matrix_scaled = scaler.transform(param_matrix)
        param_matrix_selected = selector.transform(param_matrix_scaled)

        # Predict performance
        predictions = model.predict(param_matrix_selected)

        # Find optimal parameters
        if target_metric in ["avg_pdr", "throughput", "mac_efficiency"]:
            # Maximize these metrics
            best_idx = np.argmax(predictions)
        else:
            # Minimize these metrics (delay, jitter, etc.)
            best_idx = np.argmin(predictions)

        optimal_params = {}
        for i, param in enumerate(param_ranges.keys()):
            optimal_params[param] = param_matrix[best_idx, i]

        optimal_performance = predictions[best_idx]

        # Compute confidence intervals
        sorted_predictions = np.sort(predictions)
        ci_lower = np.percentile(sorted_predictions, 5)
        ci_upper = np.percentile(sorted_predictions, 95)

        optimization_result = {
            "target_metric": target_metric,
            "optimal_parameters": optimal_params,
            "predicted_performance": optimal_performance,
            "confidence_interval": (ci_lower, ci_upper),
            "parameter_ranges": param_ranges,
            "optimization_method": "random_search",
        }

        print("Optimal parameters found:")
        for param, value in optimal_params.items():
            print(f"  {param}: {value:.2f}")
        print(f"Predicted {target_metric}: {optimal_performance:.3f}")
        print(f"95% CI: [{ci_lower:.3f}, {ci_upper:.3f}]")

        return optimization_result

    def generate_visualizations(
        self, df: pd.DataFrame, output_dir: str = "ml_analysis_plots"
    ):
        """Generate comprehensive visualizations for ML analysis."""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        print("Generating ML analysis visualizations...")

        # Model performance comparison
        self._plot_model_performance(output_path)

        # Feature importance analysis
        self._plot_feature_importance(output_path)

        # Prediction vs actual plots
        self._plot_predictions_vs_actual(df, output_path)

        # Anomaly detection visualization
        if hasattr(self, "anomaly_detectors") and self.anomaly_detectors:
            df_anomalies, _ = self.detect_anomalies(df.copy())
            self._plot_anomalies(df_anomalies, output_path)

        # Parameter optimization landscape
        self._plot_optimization_landscape(df, output_path)

        # Model interpretability plots
        self._plot_model_interpretability(df, output_path)

        print(f"Visualizations saved to {output_path}")

    def _plot_model_performance(self, output_dir: Path):
        """Plot model performance comparison."""
        if not self.model_performance:
            return

        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle(
            "Machine Learning Model Performance Analysis",
            fontsize=16,
            fontweight="bold",
        )

        targets = list(self.model_performance.keys())
        metrics = ["r2_score", "mse", "mae", "cv_score"]

        for i, metric in enumerate(metrics):
            ax = axes[i // 2, i % 2]
            values = [
                self.model_performance[target].get(metric, 0) for target in targets
            ]

            bars = ax.bar(targets, values)
            ax.set_title(f'{metric.replace("_", " ").title()}')
            ax.set_ylabel(metric.replace("_", " ").title())

            # Add value labels
            for bar, value in zip(bars, values):
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.01,
                    ".3f",
                    ha="center",
                    va="bottom",
                )

            ax.tick_params(axis="x", rotation=45)

        plt.tight_layout()
        plt.savefig(
            output_dir / "model_performance_comparison.png",
            dpi=300,
            bbox_inches="tight",
        )
        plt.close()

    def _plot_feature_importance(self, output_dir: Path):
        """Plot feature importance for each model."""
        if not self.feature_importance:
            return

        n_targets = len(self.feature_importance)
        fig, axes = plt.subplots(n_targets, 1, figsize=(12, 6 * n_targets))
        if n_targets == 1:
            axes = [axes]

        fig.suptitle("Feature Importance Analysis", fontsize=16, fontweight="bold")

        for i, (target, importance) in enumerate(self.feature_importance.items()):
            ax = axes[i]

            features = list(importance.keys())
            values = list(importance.values())

            # Sort by importance
            sorted_idx = np.argsort(values)[::-1]
            features = [features[j] for j in sorted_idx]
            values = [values[j] for j in sorted_idx]

            bars = ax.barh(features, values)
            ax.set_title(f"Feature Importance for {target}")
            ax.set_xlabel("Importance Score")

            # Add value labels
            for bar, value in zip(bars, values):
                ax.text(
                    bar.get_width() + 0.001,
                    bar.get_y() + bar.get_height() / 2,
                    ".3f",
                    ha="left",
                    va="center",
                )

        plt.tight_layout()
        plt.savefig(
            output_dir / "feature_importance_analysis.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_predictions_vs_actual(self, df: pd.DataFrame, output_dir: Path):
        """Plot predictions vs actual values."""
        if not self.models or df.empty:
            return

        targets = list(self.models.keys())
        n_targets = len(targets)
        n_cols = min(3, n_targets)
        n_rows = (n_targets + n_cols - 1) // n_cols

        fig, axes = plt.subplots(n_rows, n_cols, figsize=(5 * n_cols, 4 * n_rows))
        if n_targets == 1:
            axes = [axes]
        elif n_rows == 1:
            axes = axes.flatten()

        fig.suptitle(
            "Model Predictions vs Actual Values", fontsize=16, fontweight="bold"
        )

        for i, target in enumerate(targets):
            if target not in df.columns:
                continue

            ax = axes[i] if n_targets > 1 else axes[0]

            # Get predictions for the entire dataset
            feature_cols = [
                col
                for col in df.columns
                if col != target and col in self.scalers[target].feature_names_in_
            ]
            X = df[feature_cols].fillna(df[feature_cols].mean())

            try:
                X_scaled = self.scalers[target].transform(X)
                X_selected = self.feature_selectors[target].transform(X_scaled)
                y_pred = self.models[target].predict(X_selected)

                y_actual = df[target].values

                # Scatter plot
                ax.scatter(y_actual, y_pred, alpha=0.6, s=30)
                ax.plot(
                    [y_actual.min(), y_actual.max()],
                    [y_actual.min(), y_actual.max()],
                    "r--",
                    linewidth=2,
                    label="Perfect Prediction",
                )

                ax.set_xlabel(f"Actual {target}")
                ax.set_ylabel(f"Predicted {target}")
                ax.set_title(f"{target} Prediction")
                ax.legend()
                ax.grid(True, alpha=0.3)

                # Add R² score
                r2 = r2_score(y_actual, y_pred)
                ax.text(
                    0.05,
                    0.95,
                    ".3f",
                    transform=ax.transAxes,
                    fontsize=12,
                    verticalalignment="top",
                    bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
                )

            except Exception as e:
                ax.text(
                    0.5,
                    0.5,
                    f"Error: {e}",
                    ha="center",
                    va="center",
                    transform=ax.transAxes,
                )

        # Hide empty subplots
        for i in range(len(targets), len(axes)):
            axes[i].set_visible(False)

        plt.tight_layout()
        plt.savefig(
            output_dir / "predictions_vs_actual.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_anomalies(self, df_anomalies: pd.DataFrame, output_dir: Path):
        """Plot anomaly detection results."""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle(
            "Network Anomaly Detection Analysis", fontsize=16, fontweight="bold"
        )

        # Anomaly score distribution
        ax = axes[0, 0]
        sns.histplot(data=df_anomalies, x="anomaly_score", hue="is_anomaly", ax=ax)
        ax.set_title("Isolation Forest Anomaly Scores")
        ax.set_xlabel("Anomaly Score")
        ax.legend(["Normal", "Anomaly"])

        # Mahalanobis distance distribution
        ax = axes[0, 1]
        sns.histplot(
            data=df_anomalies,
            x="mahalanobis_distance",
            hue="statistical_anomaly",
            ax=ax,
        )
        ax.set_title("Mahalanobis Distance Distribution")
        ax.set_xlabel("Mahalanobis Distance")
        ax.legend(["Normal", "Anomaly"])

        # Performance metrics by anomaly status
        ax = axes[1, 0]
        metrics_to_plot = ["avg_pdr", "avg_delay", "throughput"]
        available_metrics = [m for m in metrics_to_plot if m in df_anomalies.columns]

        if available_metrics:
            anomaly_stats = df_anomalies.groupby("is_anomaly")[available_metrics].mean()
            anomaly_stats.T.plot(kind="bar", ax=ax)
            ax.set_title("Performance Metrics by Anomaly Status")
            ax.set_ylabel("Mean Value")
            ax.legend(["Normal", "Anomaly"])
            ax.tick_params(axis="x", rotation=45)

        # Correlation between different anomaly detection methods
        ax = axes[1, 1]
        anomaly_methods = ["is_anomaly", "statistical_anomaly", "z_score_anomaly"]
        available_methods = [m for m in anomaly_methods if m in df_anomalies.columns]

        if len(available_methods) > 1:
            correlation_matrix = df_anomalies[available_methods].corr()
            sns.heatmap(
                correlation_matrix, annot=True, cmap="coolwarm", ax=ax, center=0
            )
            ax.set_title("Anomaly Detection Method Correlation")

        plt.tight_layout()
        plt.savefig(
            output_dir / "anomaly_detection_analysis.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_optimization_landscape(self, df: pd.DataFrame, output_dir: Path):
        """Plot parameter optimization landscape."""
        if not self.models:
            return

        # Focus on speed vs PDR optimization
        target = "avg_pdr"
        if target not in self.models:
            return

        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        fig.suptitle("Parameter Optimization Landscape", fontsize=16, fontweight="bold")

        # Speed vs PDR
        ax = axes[0]
        speeds = np.linspace(0, 25, 50)
        node_counts = [15] * len(speeds)  # Fixed node count
        pause_times = [1.0] * len(speeds)
        flow_counts = [5] * len(speeds)
        packet_rates = [8] * len(speeds)

        param_matrix = np.column_stack(
            [speeds, node_counts, pause_times, flow_counts, packet_rates]
        )

        try:
            param_matrix_scaled = self.scalers[target].transform(param_matrix)
            param_matrix_selected = self.feature_selectors[target].transform(
                param_matrix_scaled
            )
            predictions = self.models[target].predict(param_matrix_selected)

            ax.plot(speeds, predictions, "b-", linewidth=2, label="Predicted PDR")
            ax.scatter(
                df["speed"],
                df[target],
                alpha=0.6,
                s=30,
                color="red",
                label="Actual Data",
            )
            ax.set_xlabel("Node Speed (m/s)")
            ax.set_ylabel("Packet Delivery Ratio")
            ax.set_title("Speed vs PDR Optimization")
            ax.legend()
            ax.grid(True, alpha=0.3)

        except Exception as e:
            ax.text(
                0.5,
                0.5,
                f"Error: {e}",
                ha="center",
                va="center",
                transform=ax.transAxes,
            )

        # Node count vs PDR
        ax = axes[1]
        speeds_fixed = [10] * 50  # Fixed speed
        node_counts = np.linspace(10, 25, 50)
        pause_times = [1.0] * len(node_counts)
        flow_counts = [5] * len(node_counts)
        packet_rates = [8] * len(node_counts)

        param_matrix = np.column_stack(
            [speeds_fixed, node_counts, pause_times, flow_counts, packet_rates]
        )

        try:
            param_matrix_scaled = self.scalers[target].transform(param_matrix)
            param_matrix_selected = self.feature_selectors[target].transform(
                param_matrix_scaled
            )
            predictions = self.models[target].predict(param_matrix_selected)

            ax.plot(node_counts, predictions, "g-", linewidth=2, label="Predicted PDR")
            ax.scatter(
                df["node_count"],
                df[target],
                alpha=0.6,
                s=30,
                color="red",
                label="Actual Data",
            )
            ax.set_xlabel("Node Count")
            ax.set_ylabel("Packet Delivery Ratio")
            ax.set_title("Node Count vs PDR Optimization")
            ax.legend()
            ax.grid(True, alpha=0.3)

        except Exception as e:
            ax.text(
                0.5,
                0.5,
                f"Error: {e}",
                ha="center",
                va="center",
                transform=ax.transAxes,
            )

        # 2D optimization landscape
        ax = axes[2]
        speeds_2d = np.linspace(0, 25, 20)
        node_counts_2d = np.linspace(10, 25, 20)
        speeds_mesh, nodes_mesh = np.meshgrid(speeds_2d, node_counts_2d)

        pause_times_2d = np.full_like(speeds_mesh, 1.0)
        flow_counts_2d = np.full_like(speeds_mesh, 5)
        packet_rates_2d = np.full_like(speeds_mesh, 8)

        param_matrix = np.column_stack(
            [
                speeds_mesh.ravel(),
                nodes_mesh.ravel(),
                pause_times_2d.ravel(),
                flow_counts_2d.ravel(),
                packet_rates_2d.ravel(),
            ]
        )

        try:
            param_matrix_scaled = self.scalers[target].transform(param_matrix)
            param_matrix_selected = self.feature_selectors[target].transform(
                param_matrix_scaled
            )
            predictions = self.models[target].predict(param_matrix_selected)
            predictions_mesh = predictions.reshape(speeds_mesh.shape)

            contour = ax.contourf(
                speeds_mesh, nodes_mesh, predictions_mesh, cmap="viridis", levels=20
            )
            plt.colorbar(contour, ax=ax, label="Predicted PDR")
            ax.set_xlabel("Node Speed (m/s)")
            ax.set_ylabel("Node Count")
            ax.set_title("2D Optimization Landscape")

        except Exception as e:
            ax.text(
                0.5,
                0.5,
                f"Error: {e}",
                ha="center",
                va="center",
                transform=ax.transAxes,
            )

        plt.tight_layout()
        plt.savefig(
            output_dir / "optimization_landscape.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def _plot_model_interpretability(self, df: pd.DataFrame, output_dir: Path):
        """Plot model interpretability visualizations."""
        if not self.models or df.empty:
            return

        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle("Model Interpretability Analysis", fontsize=16, fontweight="bold")

        # Partial dependence plot (simplified)
        ax = axes[0, 0]
        target = list(self.models.keys())[0] if self.models else None
        if target and "speed" in df.columns:
            speeds = np.linspace(df["speed"].min(), df["speed"].max(), 50)
            partial_effects = []

            for speed_val in speeds:
                # Create synthetic data with varying speed
                synthetic_data = df.sample(n=min(100, len(df)), random_state=42).copy()
                synthetic_data["speed"] = speed_val

                try:
                    feature_cols = [
                        col for col in synthetic_data.columns if col != target
                    ]
                    X = synthetic_data[feature_cols].fillna(
                        synthetic_data[feature_cols].mean()
                    )
                    X_scaled = self.scalers[target].transform(X)
                    X_selected = self.feature_selectors[target].transform(X_scaled)
                    predictions = self.models[target].predict(X_selected)
                    partial_effects.append(np.mean(predictions))
                except:
                    partial_effects.append(np.nan)

            ax.plot(speeds, partial_effects, "b-", linewidth=2)
            ax.set_xlabel("Speed (m/s)")
            ax.set_ylabel(f"Partial Effect on {target}")
            ax.set_title("Partial Dependence Plot: Speed")
            ax.grid(True, alpha=0.3)

        # Feature correlation with predictions
        ax = axes[0, 1]
        if self.feature_importance:
            target = list(self.feature_importance.keys())[0]
            features = list(self.feature_importance[target].keys())
            importance = list(self.feature_importance[target].values())

            # Also compute correlation with target
            correlations = []
            for feature in features:
                if feature in df.columns and target in df.columns:
                    corr = df[feature].corr(df[target])
                    correlations.append(abs(corr))
                else:
                    correlations.append(0)

            x = np.arange(len(features))
            width = 0.35

            ax.bar(
                x - width / 2, importance, width, label="Feature Importance", alpha=0.7
            )
            ax.bar(
                x + width / 2,
                correlations,
                width,
                label="Correlation with Target",
                alpha=0.7,
            )

            ax.set_xlabel("Features")
            ax.set_ylabel("Score")
            ax.set_title("Feature Importance vs Correlation")
            ax.set_xticks(x)
            ax.set_xticklabels(features, rotation=45, ha="right")
            ax.legend()

        # Residual analysis
        ax = axes[1, 0]
        if self.models and df is not None:
            target = list(self.models.keys())[0]
            feature_cols = [col for col in df.columns if col != target]

            try:
                X = df[feature_cols].fillna(df[feature_cols].mean())
                y_actual = df[target].values

                X_scaled = self.scalers[target].transform(X)
                X_selected = self.feature_selectors[target].transform(X_scaled)
                y_pred = self.models[target].predict(X_selected)

                residuals = y_actual - y_pred

                ax.scatter(y_pred, residuals, alpha=0.6, s=30)
                ax.axhline(y=0, color="r", linestyle="--", linewidth=2)
                ax.set_xlabel("Predicted Values")
                ax.set_ylabel("Residuals")
                ax.set_title("Residual Analysis")
                ax.grid(True, alpha=0.3)

            except Exception as e:
                ax.text(
                    0.5,
                    0.5,
                    f"Error: {e}",
                    ha="center",
                    va="center",
                    transform=ax.transAxes,
                )

        # Prediction uncertainty estimation
        ax = axes[1, 1]
        if hasattr(self, "models") and self.models:
            target = list(self.models.keys())[0]
            if hasattr(self.models[target], "estimators_"):  # Ensemble model
                # Use ensemble to estimate uncertainty
                feature_cols = [col for col in df.columns if col != target]
                X = df[feature_cols].fillna(df[feature_cols].mean())

                try:
                    X_scaled = self.scalers[target].transform(X)
                    X_selected = self.feature_selectors[target].transform(X_scaled)

                    # Get predictions from individual trees
                    tree_predictions = np.array(
                        [
                            tree.predict(X_selected)
                            for tree in self.models[target].estimators_
                        ]
                    )

                    prediction_std = np.std(tree_predictions, axis=0)
                    prediction_mean = np.mean(tree_predictions, axis=0)

                    ax.scatter(prediction_mean, prediction_std, alpha=0.6, s=30)
                    ax.set_xlabel("Mean Prediction")
                    ax.set_ylabel("Prediction Standard Deviation")
                    ax.set_title("Prediction Uncertainty")
                    ax.grid(True, alpha=0.3)

                except Exception as e:
                    ax.text(
                        0.5,
                        0.5,
                        f"Error: {e}",
                        ha="center",
                        va="center",
                        transform=ax.transAxes,
                    )

        plt.tight_layout()
        plt.savefig(
            output_dir / "model_interpretability.png", dpi=300, bbox_inches="tight"
        )
        plt.close()

    def save_models(self, output_dir: str = "ml_models"):
        """Save trained models and metadata."""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # Save models
        for target, model in self.models.items():
            model_file = output_path / f"model_{target}.joblib"
            joblib.dump(model, model_file)

        # Save scalers
        for target, scaler in self.scalers.items():
            scaler_file = output_path / f"scaler_{target}.joblib"
            joblib.dump(scaler, scaler_file)

        # Save feature selectors
        for target, selector in self.feature_selectors.items():
            selector_file = output_path / f"selector_{target}.joblib"
            joblib.dump(selector, selector_file)

        # Save metadata
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "model_performance": self.model_performance,
            "feature_importance": self.feature_importance,
            "targets": list(self.models.keys()),
            "n_features": {
                target: len(self.feature_selectors[target].get_support())
                for target in self.feature_selectors.keys()
            },
        }

        with open(output_path / "model_metadata.json", "w") as f:
            json.dump(metadata, f, indent=2, default=str)

        print(f"Models and metadata saved to {output_path}")

    def run_complete_analysis(self, data_path: Optional[str] = None):
        """Run the complete ML analysis pipeline."""
        print("Starting Machine Learning Performance Analysis")
        print("=" * 60)

        # Load data
        df = self.load_data(data_path)

        # Build prediction models
        print("\nBuilding predictive models...")
        self.build_prediction_models(df)

        # Detect anomalies
        print("\nDetecting network anomalies...")
        df_anomalies, anomaly_summary = self.detect_anomalies(df)

        # Parameter optimization
        print("\nOptimizing network parameters...")
        optimization_results = {}
        for target in ["avg_pdr", "avg_delay", "throughput"]:
            if target in self.models:
                opt_result = self.optimize_parameters(df, target)
                optimization_results[target] = opt_result

        # Generate visualizations
        print("\nGenerating analysis visualizations...")
        self.generate_visualizations(df)

        # Save models
        print("\nSaving models and results...")
        self.save_models()

        # Generate summary report
        print("\nGenerating analysis summary...")
        summary_report = self._generate_ml_summary_report(
            df, anomaly_summary, optimization_results
        )

        print("=" * 60)
        print("Machine Learning Analysis Complete!")
        print(f"Summary report saved as ml_analysis_summary.md")

        return summary_report

    def _generate_ml_summary_report(
        self, df: pd.DataFrame, anomaly_summary: Dict, optimization_results: Dict
    ) -> str:
        """Generate comprehensive ML analysis summary."""
        report = f"""# Machine Learning Network Performance Analysis Report

Generated on: {datetime.now().strftime('%Y-%m:%d %H:%M:%S')}

## Dataset Overview

- **Total Samples:** {len(df)}
- **Features:** {len(df.columns)}
- **Target Metrics:** {list(self.models.keys()) if self.models else 'None'}

## Model Performance Summary

"""

        if self.model_performance:
            for target, perf in self.model_performance.items():
                report += f"""### {target} Prediction Model

- **Best Model:** {perf['model_name']}
- **R² Score:** {perf['r2_score']:.3f}
- **Mean Squared Error:** {perf['mse']:.3f}
- **Mean Absolute Error:** {perf['mae']:.3f}
- **Cross-Validation Score:** {perf['cv_score']:.3f}
- **Selected Features:** {', '.join(perf['selected_features'])}

"""

        report += f"""
## Anomaly Detection Results

- **Total Samples:** {anomaly_summary['total_samples']}
- **Isolation Forest Anomalies:** {anomaly_summary['anomalies_detected_if']} ({anomaly_summary['anomalies_detected_if']/anomaly_summary['total_samples']*100:.1f}%)
- **Mahalanobis Distance Anomalies:** {anomaly_summary['anomalies_detected_mahalanobis']} ({anomaly_summary['anomalies_detected_mahalanobis']/anomaly_summary['total_samples']*100:.1f}%)
- **Z-Score Anomalies:** {anomaly_summary['anomalies_detected_zscore']} ({anomaly_summary['anomalies_detected_zscore']/anomaly_summary['total_samples']*100:.1f}%)

## Parameter Optimization Results

"""

        for target, opt_result in optimization_results.items():
            if opt_result:
                report += f"""### Optimal Parameters for {target}

- **Predicted Performance:** {opt_result['predicted_performance']:.3f}
- **Confidence Interval:** [{opt_result['confidence_interval'][0]:.3f}, {opt_result['confidence_interval'][1]:.3f}]

**Optimal Parameters:**
"""
                for param, value in opt_result["optimal_parameters"].items():
                    report += f"- **{param}:** {value:.3f}\n"

        report += f"""
## Key Insights

### Feature Importance
"""

        if self.feature_importance:
            for target, importance in self.feature_importance.items():
                report += f"""
**{target} - Top Features:**
"""
                sorted_features = sorted(
                    importance.items(), key=lambda x: x[1], reverse=True
                )
                for feature, imp in sorted_features[:5]:
                    report += f"- {feature}: {imp:.3f}\n"

        report += f"""
## Recommendations

### For Network Optimization
1. **Mobility Management:** Reduce node speeds to below {optimization_results.get('avg_pdr', {}).get('optimal_parameters', {}).get('speed', 10):.1f} m/s for optimal PDR
2. **Topology Design:** Maintain node counts around {optimization_results.get('avg_pdr', {}).get('optimal_parameters', {}).get('node_count', 15):.0f} for best performance
3. **Traffic Engineering:** Limit flow counts to {optimization_results.get('avg_pdr', {}).get('optimal_parameters', {}).get('flow_count', 5):.0f} concurrent flows

### For Protocol Improvements
1. **Anomaly Detection:** Implement real-time monitoring using the trained anomaly detection models
2. **Adaptive Parameters:** Use ML models for dynamic parameter adjustment based on network conditions
3. **Predictive Maintenance:** Predict and prevent network performance degradation

### For Future Research
1. **Deep Learning:** Explore neural network architectures for more complex performance prediction
2. **Reinforcement Learning:** Implement adaptive routing protocols using RL techniques
3. **Federated Learning:** Develop distributed ML models for multi-domain network optimization

---
*This report was automatically generated by the ML Performance Analyzer*
"""

        # Save report
        with open("ml_analysis_summary.md", "w") as f:
            f.write(report)

        return report


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Machine Learning Network Performance Analyzer"
    )
    parser.add_argument("--data", help="Path to experimental data CSV file")
    parser.add_argument(
        "--output-dir", default="ml_analysis_output", help="Output directory"
    )
    parser.add_argument(
        "--targets",
        nargs="+",
        default=["avg_pdr", "avg_delay", "throughput"],
        help="Target metrics to model",
    )
    parser.add_argument("--no-plots", action="store_true", help="Skip plot generation")
    parser.add_argument(
        "--contamination",
        type=float,
        default=0.1,
        help="Anomaly detection contamination rate",
    )

    args = parser.parse_args()

    # Create analyzer
    analyzer = MLPerformanceAnalyzer(args.data)

    # Run complete analysis
    analyzer.run_complete_analysis(args.data)


if __name__ == "__main__":
    main()
