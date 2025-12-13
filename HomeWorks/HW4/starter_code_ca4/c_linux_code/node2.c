#include <stdio.h>
#include "dv_shared.h"
#include "dv_stats.h"

extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;
extern int stats_updates_suppressed;

static struct distance_table dt2;
static int connectcosts2[NODES] = {3, 1, 0, 2};
static int mincost2[NODES];
static int nexthop2[NODES];
static int last_sent2[NODES][NODES];
static const int neighbors2[] = {0, 1, 3};
static const int neighbor_count2 = 3;
static const int POISON_REVERSE_2 = 1;
static int stats_sent2 = 0;
static int stats_rcvd2 = 0;
static int stats_suppressed2 = 0;
static int stats_linkchg2 = 0;

void tolayer2(struct rtpkt packet);
void printdt2(struct distance_table *dtptr);
static void sendUpdate2(void);
static void buildPacket2(struct rtpkt *pkt, int neighbor);
void node2_dump(void);
void node2_report_stats(void);

static void buildPacket2(struct rtpkt *pkt, int neighbor)
{
  int i;
  int vector[NODES];
  pkt->sourceid = 2;
  pkt->destid = neighbor;
  dv_build_vector(mincost2, nexthop2, neighbor, POISON_REVERSE_2, vector);
  for (i = 0; i < NODES; i++)
    pkt->mincost[i] = vector[i];
}

static void sendUpdate2(void)
{
  struct rtpkt pkt;
  int i, j;
  int sent = 0;
  int vector[NODES];

  for (i = 0; i < neighbor_count2; i++)
  {
    int neighbor = neighbors2[i];
    buildPacket2(&pkt, neighbor);
    for (j = 0; j < NODES; j++)
      vector[j] = pkt.mincost[j];

    if (!dv_vector_differs(vector, last_sent2[neighbor]))
    {
      stats_suppressed2++;
      stats_updates_suppressed++;
      continue;
    }

    tolayer2(pkt);
    dv_copy_vector(last_sent2[neighbor], vector);
    sent = 1;
    stats_sent2++;
  }

  if (sent && TRACE > 1)
    printf("At time t=%.3f, node 2 sending updates.\n", clocktime);
}

void rtinit2()
{
  int i;
  printf("rtinit2 called at t=%.3f\n", clocktime);

  dv_init_table(&dt2, connectcosts2);
  dv_init_last_sent(last_sent2);
  for (i = 0; i < NODES; i++)
  {
    mincost2[i] = INF;
    nexthop2[i] = -1;
  }

  dv_recompute(&dt2, mincost2, nexthop2);
  sendUpdate2();
}

void rtupdate2(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  stats_rcvd2++;
  if (TRACE > 1)
    printf("rtupdate2 called at t=%.3f. Received pkt from %d\n", clocktime, src);

  dv_apply_update(&dt2, connectcosts2, src, rcvdpkt->mincost);

  if (dv_recompute(&dt2, mincost2, nexthop2))
  {
    if (TRACE > 1)
      printf("Node 2: Min costs changed, sending updates.\n");
    sendUpdate2();
  }
  if (TRACE > 1)
    printdt2(&dt2);
}

void printdt2(struct distance_table *dtptr)
{
  printf("                via     \n");
  printf("   D2 |    0     1    3 \n");
  printf("  ----|-----------------\n");
  printf("     0|  %3d   %3d   %3d\n", dtptr->costs[0][0], dtptr->costs[0][1], dtptr->costs[0][3]);
  printf("dest 1|  %3d   %3d   %3d\n", dtptr->costs[1][0], dtptr->costs[1][1], dtptr->costs[1][3]);
  printf("     3|  %3d   %3d   %3d\n", dtptr->costs[3][0], dtptr->costs[3][1], dtptr->costs[3][3]);
}

void node2_dump(void)
{
  printf("\n=== Node 2 distance table at t=%.3f ===\n", clocktime);
  printdt2(&dt2);
}

void node2_report_stats(void)
{
  printf("Node 2 stats: sent=%d suppressed=%d rcvd=%d linkchg=%d\n",
         stats_sent2, stats_suppressed2, stats_rcvd2, stats_linkchg2);
}
