#include <stdio.h>

struct rtpkt
{
  int sourceid;
  int destid;
  int mincost[4];
};

extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;

struct distance_table
{
  int costs[4][4];
} dt2;

int connectcosts2[4] = {3, 1, 0, 2};
int mincost2[4];

void tolayer2(struct rtpkt packet);
void printdt2(struct distance_table *dtptr);

void computeMinCosts2()
{
  int i, j;
  for (i = 0; i < 4; i++)
  {
    int min = 999;
    for (j = 0; j < 4; j++)
    {
      if (dt2.costs[i][j] < min)
        min = dt2.costs[i][j];
    }
    mincost2[i] = min;
  }
}

void sendUpdate2()
{
  struct rtpkt pkt;
  int i;
  pkt.sourceid = 2;
  for (i = 0; i < 4; i++)
    pkt.mincost[i] = mincost2[i];

  /* Send to neighbors 0, 1, 3 */
  pkt.destid = 0;
  tolayer2(pkt);
  pkt.destid = 1;
  tolayer2(pkt);
  pkt.destid = 3;
  tolayer2(pkt);
}

void rtinit2()
{
  int i, j;
  printf("rtinit2 called at t=%.3f\n", clocktime);

  for (i = 0; i < 4; i++)
  {
    for (j = 0; j < 4; j++)
      dt2.costs[i][j] = 999;
  }

  dt2.costs[0][0] = 3;
  dt2.costs[1][1] = 1;
  dt2.costs[2][2] = 0;
  dt2.costs[3][3] = 2;

  computeMinCosts2();
  sendUpdate2();
}

void rtupdate2(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  int i;
  int changed = 0;

  if (TRACE > 1)
    printf("rtupdate2 called at t=%.3f. Received pkt from %d\n", clocktime, src);

  for (i = 0; i < 4; i++)
  {
    int new_cost = connectcosts2[src] + rcvdpkt->mincost[i];
    if (new_cost > 999)
      new_cost = 999;
    dt2.costs[i][src] = new_cost;
  }

  for (i = 0; i < 4; i++)
  {
    int current_min = 999;
    int j;
    for (j = 0; j < 4; j++)
    {
      if (dt2.costs[i][j] < current_min)
        current_min = dt2.costs[i][j];
    }
    if (current_min != mincost2[i])
    {
      changed = 1;
      mincost2[i] = current_min;
    }
  }

  if (changed)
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
