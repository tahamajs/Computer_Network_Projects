#include <stdio.h>
#include "dv_shared.h"
#include "dv_stats.h"

extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;
extern int stats_updates_suppressed;

static struct distance_table dt3;
static int connectcosts3[NODES] = {7, INF, 2, 0};
static int mincost3[NODES];
static int nexthop3[NODES];
static int last_sent3[NODES][NODES];
static const int neighbors3[] = {0, 2};
static const int neighbor_count3 = 2;
static const int POISON_REVERSE_3 = 1;
static int stats_sent3 = 0;
static int stats_rcvd3 = 0;
static int stats_suppressed3 = 0;
static int stats_linkchg3 = 0;

void tolayer2(struct rtpkt packet);
void printdt3(struct distance_table *dtptr);
static void sendUpdate3(void);
static void buildPacket3(struct rtpkt *pkt, int neighbor);
void node3_dump(void);
void node3_report_stats(void);

static void buildPacket3(struct rtpkt *pkt, int neighbor)
{
  int i;
  int vector[NODES];
  pkt->sourceid = 3;
  pkt->destid = neighbor;
  dv_build_vector(mincost3, nexthop3, neighbor, POISON_REVERSE_3, vector);
  for (i = 0; i < NODES; i++)
    pkt->mincost[i] = vector[i];
}

static void sendUpdate3(void)
{
  struct rtpkt pkt;
  int i, j;
  int sent = 0;
  int vector[NODES];

  for (i = 0; i < neighbor_count3; i++)
  {
    int neighbor = neighbors3[i];
    buildPacket3(&pkt, neighbor);
    for (j = 0; j < NODES; j++)
      vector[j] = pkt.mincost[j];

    if (!dv_vector_differs(vector, last_sent3[neighbor]))
    {
      stats_suppressed3++;
      stats_updates_suppressed++;
      continue;
    }

    tolayer2(pkt);
    dv_copy_vector(last_sent3[neighbor], vector);
    sent = 1;
    stats_sent3++;
  }

  if (sent && TRACE > 1)
    printf("At time t=%.3f, node 3 sending updates.\n", clocktime);
}

void rtinit3()
{
  int i;
  printf("rtinit3 called at t=%.3f\n", clocktime);

  dv_init_table(&dt3, connectcosts3);
  dv_init_last_sent(last_sent3);
  for (i = 0; i < NODES; i++)
  {
    mincost3[i] = INF;
    nexthop3[i] = -1;
  }

  dv_recompute(&dt3, mincost3, nexthop3);
  sendUpdate3();
}

void rtupdate3(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  stats_rcvd3++;
  if (TRACE > 1)
    printf("rtupdate3 called at t=%.3f. Received pkt from %d\n", clocktime, src);

  dv_apply_update(&dt3, connectcosts3, src, rcvdpkt->mincost);

  if (dv_recompute(&dt3, mincost3, nexthop3))
  {
    if (TRACE > 1)
      printf("Node 3: Min costs changed, sending updates.\n");
    sendUpdate3();
  }
  if (TRACE > 1)
    printdt3(&dt3);
}

void printdt3(struct distance_table *dtptr)
{
  printf("             via     \n");
  printf("   D3 |    0     2 \n");
  printf("  ----|-----------\n");
  printf("     0|  %3d   %3d\n", dtptr->costs[0][0], dtptr->costs[0][2]);
  printf("dest 1|  %3d   %3d\n", dtptr->costs[1][0], dtptr->costs[1][2]);
  printf("     2|  %3d   %3d\n", dtptr->costs[2][0], dtptr->costs[2][2]);
}

void node3_dump(void)
{
  printf("\n=== Node 3 distance table at t=%.3f ===\n", clocktime);
  printdt3(&dt3);
}

void node3_report_stats(void)
{
  printf("Node 3 stats: sent=%d suppressed=%d rcvd=%d linkchg=%d\n",
         stats_sent3, stats_suppressed3, stats_rcvd3, stats_linkchg3);
}
