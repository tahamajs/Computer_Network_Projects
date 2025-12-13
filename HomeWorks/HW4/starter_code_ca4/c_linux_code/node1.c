#include <stdio.h>
#include "dv_shared.h"
#include "dv_stats.h"

extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;
extern int stats_updates_suppressed;

#define DUMP_ON_CHANGE 1

static struct distance_table dt1;
static int connectcosts1[NODES] = {1, 0, 1, INF};
static int mincost1[NODES];
static int nexthop1[NODES];
static int last_sent1[NODES][NODES];
static const int neighbors1[] = {0, 2};
static const int neighbor_count1 = 2;
static const int POISON_REVERSE_1 = 0;

void tolayer2(struct rtpkt packet);
void printdt1(struct distance_table *dtptr);
static void sendUpdate1(void);
static void buildPacket1(struct rtpkt *pkt, int neighbor);
void dump1(void);

static void buildPacket1(struct rtpkt *pkt, int neighbor)
{
  int i;
  int vector[NODES];
  pkt->sourceid = 1;
  pkt->destid = neighbor;
  dv_build_vector(mincost1, nexthop1, neighbor, POISON_REVERSE_1, vector);
  for (i = 0; i < NODES; i++)
    pkt->mincost[i] = vector[i];
}

static void sendUpdate1(void)
{
  struct rtpkt pkt;
  int i, j;
  int sent = 0;
  int suppressed = 0;
  int vector[NODES];

  for (i = 0; i < neighbor_count1; i++)
  {
    int neighbor = neighbors1[i];
    buildPacket1(&pkt, neighbor);
    for (j = 0; j < NODES; j++)
      vector[j] = pkt.mincost[j];

    if (!dv_vector_differs(vector, last_sent1[neighbor]))
    {
      suppressed++;
      continue;
    }

    tolayer2(pkt);
    dv_copy_vector(last_sent1[neighbor], vector);
    sent = 1;
  }

  if (suppressed > 0)
    stats_updates_suppressed += suppressed;
}

void rtinit1()
{
  int i;
  printf("rtinit1 called at t=%.3f\n", clocktime);

  dv_init_table(&dt1, connectcosts1);
  dv_init_last_sent(last_sent1);
  for (i = 0; i < NODES; i++)
  {
    mincost1[i] = INF;
    nexthop1[i] = -1;
  }

  dv_recompute(&dt1, mincost1, nexthop1);
  sendUpdate1();
}

void rtupdate1(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  if (TRACE > 1)
    printf("rtupdate1 called at t=%.3f. Received pkt from %d\n", clocktime, src);

  dv_apply_update(&dt1, connectcosts1, src, rcvdpkt->mincost);

  if (dv_recompute(&dt1, mincost1, nexthop1))
  {
    if (TRACE > 1)
      printf("Node 1: Min costs changed, sending updates.\n");
    if (DUMP_ON_CHANGE)
      dump1();
    sendUpdate1();
  }
  if (TRACE > 1)
    printdt1(&dt1);
}

void printdt1(struct distance_table *dtptr)
{
  printf("             via   \n");
  printf("   D1 |    0     2 \n");
  printf("  ----|-----------\n");
  printf("     0|  %3d   %3d\n", dtptr->costs[0][0], dtptr->costs[0][2]);
  printf("dest 2|  %3d   %3d\n", dtptr->costs[2][0], dtptr->costs[2][2]);
  printf("     3|  %3d   %3d\n", dtptr->costs[3][0], dtptr->costs[3][2]);
}

void linkhandler1(int linkid, int newcost)
{
  int i;
  int changed = 0;

  printf("linkhandler1 called at t=%.3f. Link %d cost changed from %d to %d\n",
         clocktime, linkid, connectcosts1[linkid], newcost);
  connectcosts1[linkid] = newcost;
  for (i = 0; i < NODES; i++)
  {
    dt1.costs[i][linkid] = INF;
  }
  dt1.costs[linkid][linkid] = newcost;

  if (dv_recompute(&dt1, mincost1, nexthop1))
    changed = 1;

  if (changed)
  {
    if (DUMP_ON_CHANGE)
      dump1();
    sendUpdate1();
  }
}

void dump1(void)
{
  printf("\n=== Node 1 distance table at t=%.3f ===\n", clocktime);
  dv_print_vector("mincost", 1, mincost1);
  printdt1(&dt1);
}
