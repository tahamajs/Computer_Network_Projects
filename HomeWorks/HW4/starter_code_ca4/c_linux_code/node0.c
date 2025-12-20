#include <stdio.h>
#include "dv_shared.h"
#include "dv_stats.h"

#define POISON_REVERSE 1

extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;
extern int stats_updates_suppressed;

/* Global variables for Node 0 (File Scope) */
static struct distance_table dt0;

/* Direct link costs to neighbors */
static int connectcosts0[NODES] = {0, 1, 3, 7};
static int mincost0[NODES];
static int nexthop0[NODES];
static int last_sent0[NODES][NODES];
static const int neighbors0[] = {1, 2, 3};
static const int neighbor_count0 = 3;
static int stats_sent0 = 0;
static int stats_rcvd0 = 0;
static int stats_suppressed0 = 0;
static int stats_linkchg0 = 0;

/* Forward declarations */
void tolayer2(struct rtpkt packet);
void printdt0(struct distance_table *dtptr);
static void sendUpdate0(void);
static void buildPacket0(struct rtpkt *pkt, int neighbor);
void node0_dump(void);
void node0_report_stats(void);

/* Build packet for a specific neighbor, applying poison reverse */
static void buildPacket0(struct rtpkt *pkt, int neighbor)
{
  int i;
  int vector[NODES];
  pkt->sourceid = 0;
  pkt->destid = neighbor;
  dv_build_vector(mincost0, nexthop0, neighbor, POISON_REVERSE, vector);
  for (i = 0; i < NODES; i++)
    pkt->mincost[i] = vector[i];
}

/* Helper to send updates to neighbors (only if vector changed for that neighbor) */
static void sendUpdate0(void)
{
  struct rtpkt pkt;
  int i, j;
  int sent = 0;
  int vector[NODES];

  for (i = 0; i < neighbor_count0; i++)
  {
    int neighbor = neighbors0[i];
    buildPacket0(&pkt, neighbor);
    for (j = 0; j < NODES; j++)
      vector[j] = pkt.mincost[j];

    if (!dv_vector_differs(vector, last_sent0[neighbor]))
    {
      stats_suppressed0++;
      stats_updates_suppressed++;
      continue;
    }

    tolayer2(pkt);
    dv_copy_vector(last_sent0[neighbor], vector);
    sent = 1;
    stats_sent0++;
  }

  if (sent && TRACE > 1)
    printf("At time t=%.3f, node 0 sending updates.\n", clocktime);
}

void rtinit0()
{
  int i;
  printf("rtinit0 called at t=%.3f\n", clocktime);

  dv_init_table(&dt0, connectcosts0);
  dv_init_last_sent(last_sent0);
  for (i = 0; i < NODES; i++)
  {
    mincost0[i] = INF;
    nexthop0[i] = -1;
  }

  dv_recompute(&dt0, mincost0, nexthop0);
  sendUpdate0();
}

void rtupdate0(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  stats_rcvd0++;

  if (TRACE > 1)
  {
    printf("rtupdate0 called at t=%.3f. Received pkt from %d\n", clocktime, src);
  }

  dv_apply_update(&dt0, connectcosts0, src, rcvdpkt->mincost);

  if (dv_recompute(&dt0, mincost0, nexthop0))
  {
    if (TRACE > 1)
      printf("Node 0: Min costs changed, sending updates.\n");
    sendUpdate0();
  }
  if (TRACE > 1)
    printdt0(&dt0);
}

void printdt0(struct distance_table *dtptr)
{
  printf("             via     \n");
  printf("   D0 |    1     2    3 \n");
  printf("  -----|-----------------\n");
  printf("     1|  %3d   %3d   %3d\n", dtptr->costs[1][1], dtptr->costs[1][2], dtptr->costs[1][3]);
  printf("dest 2|  %3d    %3d   %3d\n", dtptr->costs[2][1], dtptr->costs[2][2], dtptr->costs[2][3]);
  printf("     3|  %3d   %3d   %3d\n", dtptr->costs[3][1], dtptr->costs[3][2], dtptr->costs[3][3]);
}

/* Bonus Part: Link Handler */
void linkhandler0(int linkid, int newcost)
{
  int i;
  int old_link_cost = connectcosts0[linkid];
  int changed = 0;
  stats_linkchg0++;
  printf("linkhandler0 called at t=%.3f. Link %d cost changed from %d to %d\n",
         clocktime, linkid, old_link_cost, newcost);
  connectcosts0[linkid] = newcost;
  for (i = 0; i < NODES; i++)
  {
    if (dt0.costs[i][linkid] != INF)
    {
      dt0.costs[i][linkid] = dt0.costs[i][linkid] - old_link_cost + newcost;
    }
    if (i == linkid)
      dt0.costs[i][linkid] = newcost;
  }

  if (dv_recompute(&dt0, mincost0, nexthop0))
    changed = 1;

  if (changed)
    sendUpdate0();
}

void node0_dump(void)
{
  printf("\n=== Node 0 distance table at t=%.3f ===\n", clocktime);
  printdt0(&dt0);
}

void node0_report_stats(void)
{
  printf("Node 0 stats: sent=%d suppressed=%d rcvd=%d linkchg=%d\n",
         stats_sent0, stats_suppressed0, stats_rcvd0, stats_linkchg0);
}
