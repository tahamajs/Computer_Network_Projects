#ifndef DV_SHARED_H
#define DV_SHARED_H

#define NODES 4
#define INF 999

/* Global stats (defined in distance_vector.c) */
extern int g_packets_sent[NODES];
extern int g_packets_received[NODES];
extern int g_packets_suppressed[NODES];
extern int g_link_changes_applied;
extern int g_table_dumps;

/* Global stats (defined in distance_vector.c) */
extern int stats_pkts_sent;
extern int stats_pkts_rcvd;
extern int stats_updates_suppressed;
extern int stats_link_changes;

/* Common routing packet definition */
struct rtpkt
{
  int sourceid;
  int destid;
  int mincost[NODES];
};

/* Per-node distance table */
struct distance_table
{
  int costs[NODES][NODES];
};

/* Initialize table to INF, then place direct costs on the diagonal */
static void dv_init_table(struct distance_table *dt, const int connectcosts[NODES])
{
  int i, j;
  for (i = 0; i < NODES; i++)
  {
    for (j = 0; j < NODES; j++)
      dt->costs[i][j] = INF;
  }
  for (i = 0; i < NODES; i++)
    dt->costs[i][i] = connectcosts[i];
}

/* Reset last-sent cache so the first send will always trigger */
static void dv_init_last_sent(int last_sent[NODES][NODES])
{
  int i, j;
  for (i = 0; i < NODES; i++)
    for (j = 0; j < NODES; j++)
      last_sent[i][j] = -1;
}

/* Apply a received distance vector into the distance table */
static void dv_apply_update(struct distance_table *dt, const int connectcosts[NODES], int src, const int rcvd_mincost[NODES])
{
  int i;
  for (i = 0; i < NODES; i++)
  {
    int new_cost = connectcosts[src] + rcvd_mincost[i];
    if (new_cost > INF)
      new_cost = INF;
    dt->costs[i][src] = new_cost;
  }
}

/* Bellman-Ford recomputation. Returns 1 if any min cost or nexthop changed. */
static int dv_recompute(struct distance_table *dt, int mincost[NODES], int nexthop[NODES])
{
  int i, j;
  int changed = 0;
  for (i = 0; i < NODES; i++)
  {
    int best = INF;
    int besthop = -1;
    for (j = 0; j < NODES; j++)
    {
      if (dt->costs[i][j] < best)
      {
        best = dt->costs[i][j];
        besthop = j;
      }
    }
    if (best != mincost[i] || besthop != nexthop[i])
    {
      changed = 1;
      mincost[i] = best;
      nexthop[i] = besthop;
    }
  }
  return changed;
}

/* Build advertisement, optionally applying poison reverse using nexthop info */
static void dv_build_vector(const int mincost[NODES], const int nexthop[NODES], int neighbor, int poison_reverse, int out[NODES])
{
  int i;
  for (i = 0; i < NODES; i++)
  {
    int cost = mincost[i];
    if (poison_reverse && i != neighbor && nexthop[i] == neighbor && cost < INF)
      cost = INF;
    out[i] = cost;
  }
}

/* Return 1 if the two vectors differ */
static int dv_vector_differs(const int candidate[NODES], const int previous[NODES])
{
  int i;
  for (i = 0; i < NODES; i++)
  {
    if (candidate[i] != previous[i])
      return 1;
  }
  return 0;
}

static void dv_copy_vector(int dest[NODES], const int src[NODES])
{
  int i;
  for (i = 0; i < NODES; i++)
    dest[i] = src[i];
}

/* Pretty-print a distance vector with consistent formatting */
static void dv_print_vector(const char *label, int nodeid, const int vec[NODES])
{
  int i;
  fprintf(stderr, "dv_print_vector: %s node %d: [", label, nodeid);
  for (i = 0; i < NODES; i++)
  {
    fprintf(stderr, "%d", vec[i]); 
    if (i != NODES - 1)
      fprintf(stderr, "dv_print_vector: %s node %d: [", label, nodeid);
  }
  fprintf(stderr, "]\n");
}

#endif /* DV_SHARED_H */

