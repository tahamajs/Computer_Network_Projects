
### **1. Constructor: SettingsDialog::SettingsDialog(QWidget *parent)**

```cpp
SettingsDialog::SettingsDialog(QWidget *parent)
    : QDialog(parent), playerGroup(new QButtonGroup(this)), protocolGroup(new QButtonGroup(this)) {
    setupUi();
}
```

* **Purpose:**

  Initializes the SettingsDialog and sets up the user interface for selecting game options.
* **Key Steps:**

  * **Base Class Initialization:**

    Calls the `QDialog` constructor with the provided parent widget.
  * **Button Groups:**

    Creates two `QButtonGroup` objects:

    * `playerGroup` will hold the radio buttons for selecting the player.
    * `protocolGroup` will hold the radio buttons for selecting the network protocol.
      Both groups are given the dialog as their parent, which ensures proper memory management.
  * **UI Setup:**

    Calls `setupUi()` to construct and arrange the UI elements.

---

### **2. Function: setupUi()**

```cpp
void SettingsDialog::setupUi() {
    QVBoxLayout* layout = new QVBoxLayout(this);

    QLabel* playerLabel = new QLabel("Select Player:", this);
    layout->addWidget(playerLabel);

    QRadioButton* radioPlayer1 = new QRadioButton("Player 1", this);
    QRadioButton* radioPlayer2 = new QRadioButton("Player 2", this);
    playerGroup->addButton(radioPlayer1, 1);
    playerGroup->addButton(radioPlayer2, 2);
    layout->addWidget(radioPlayer1);
    layout->addWidget(radioPlayer2);
    radioPlayer1->setChecked(true);

    QLabel* protocolLabel = new QLabel("Select Protocol:", this);
    layout->addWidget(protocolLabel);

    QRadioButton* radioUDP = new QRadioButton("UDP", this);
    QRadioButton* radioTCP = new QRadioButton("TCP", this);
    protocolGroup->addButton(radioUDP, 1);
    protocolGroup->addButton(radioTCP, 2);
    layout->addWidget(radioUDP);
    layout->addWidget(radioTCP);
    radioUDP->setChecked(true);

    QDialogButtonBox* buttonBox = new QDialogButtonBox(
        QDialogButtonBox::Ok | QDialogButtonBox::Cancel, this);
    layout->addWidget(buttonBox);

    connect(buttonBox, &QDialogButtonBox::accepted, this, &SettingsDialog::accept);
    connect(buttonBox, &QDialogButtonBox::rejected, this, &SettingsDialog::reject);
}
```

* **Purpose:**

  Builds and lays out the user interface of the settings dialog.
* **Key Steps:**

  * **Layout Creation:**

    A vertical box layout (`QVBoxLayout`) is created to arrange widgets vertically.
  * **Player Selection Section:**

    * **Label:**

      Creates a `QLabel` with the text "Select Player:" and adds it to the layout.
    * **Radio Buttons:**

      Two `QRadioButton` objects are created for "Player 1" and "Player 2".
    * **Button Grouping:**

      These radio buttons are added to `playerGroup` with IDs 1 and 2 respectively, so you can later determine which button is selected.
    * **Default Selection:**

      The radio button for "Player 1" is set as checked by default.
  * **Protocol Selection Section:**

    * **Label:**

      A second `QLabel` is created with the text "Select Protocol:" and added to the layout.
    * **Radio Buttons:**

      Two more radio buttons are created for "UDP" and "TCP".
    * **Button Grouping:**

      They are added to `protocolGroup` with IDs 1 and 2 respectively.
    * **Default Selection:**

      The "UDP" radio button is set as checked by default.
  * **Dialog Buttons:**

    * **Button Box:**

      A `QDialogButtonBox` is created with OK and Cancel buttons.
    * **Layout:**

      The button box is added to the layout.
    * **Signal Connections:**

      The button box's `accepted` signal is connected to the dialog's `accept()` slot and its `rejected` signal is connected to `reject()`, which will close the dialog accordingly.

---

### **3. Function: getSelectedPlayer() const**

```cpp
int SettingsDialog::getSelectedPlayer() const {
    return playerGroup->checkedId();
}
```

* **Purpose:**

  Returns the ID of the selected player.
* **Key Points:**

  * **Retrieving the ID:**

    Uses `playerGroup->checkedId()` to return the ID of the radio button that is currently checked.
  * **Usage:**

    This value (e.g., 1 or 2) is used by the game to determine which player is local or acting as the server.

---

### **4. Function: getSelectedProtocol() const**

```cpp
QString SettingsDialog::getSelectedProtocol() const {
    // Returns "UDP" if the UDP radio button is selected; otherwise "TCP".
    return protocolGroup->checkedId() == 1 ? "UDP" : "TCP";
}
```

* **Purpose:**

  Returns the selected network protocol as a string.
* **Key Points:**

  * **Decision Logic:**

    Checks the checked ID of `protocolGroup`:

    * If the checked ID is 1 (which corresponds to the UDP radio button), returns the string "UDP".
    * Otherwise (if the checked ID is 2), returns "TCP".
  * **Usage:**

    The returned protocol string informs the game which networking mode to use.

---

### **Overall Summary**

The SettingsDialog class is designed to allow users to choose between different game options before the game starts. It provides a simple UI that:

* Lets the user select a player (Player 1 or Player 2).
* Lets the user select a network protocol (UDP or TCP).
* Provides OK and Cancel buttons to either accept or dismiss the selections.
