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
} dt3;

int connectcosts3[4] = {7, 999, 2, 0};
int mincost3[4];

void tolayer2(struct rtpkt packet);
void printdt3(struct distance_table *dtptr);

void computeMinCosts3()
{
  int i, j;
  for (i = 0; i < 4; i++)
  {
    int min = 999;
    for (j = 0; j < 4; j++)
    {
      if (dt3.costs[i][j] < min)
        min = dt3.costs[i][j];
    }
    mincost3[i] = min;
  }
}

void sendUpdate3()
{
  struct rtpkt pkt;
  int i;
  pkt.sourceid = 3;
  for (i = 0; i < 4; i++)
    pkt.mincost[i] = mincost3[i];

  /* Send to neighbors 0 and 2 */
  pkt.destid = 0;
  tolayer2(pkt);
  pkt.destid = 2;
  tolayer2(pkt);
}

void rtinit3()
{
  int i, j;
  printf("rtinit3 called at t=%.3f\n", clocktime);

  for (i = 0; i < 4; i++)
  {
    for (j = 0; j < 4; j++)
      dt3.costs[i][j] = 999;
  }

  dt3.costs[0][0] = 7;
  dt3.costs[2][2] = 2;
  dt3.costs[3][3] = 0;

  computeMinCosts3();
  sendUpdate3();
}

void rtupdate3(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  int i;
  int changed = 0;

  if (TRACE > 1)
    printf("rtupdate3 called at t=%.3f. Received pkt from %d\n", clocktime, src);

  for (i = 0; i < 4; i++)
  {
    int new_cost = connectcosts3[src] + rcvdpkt->mincost[i];
    if (new_cost > 999)
      new_cost = 999;
    dt3.costs[i][src] = new_cost;
  }

  for (i = 0; i < 4; i++)
  {
    int current_min = 999;
    int j;
    for (j = 0; j < 4; j++)
    {
      if (dt3.costs[i][j] < current_min)
        current_min = dt3.costs[i][j];
    }
    if (current_min != mincost3[i])
    {
      changed = 1;
      mincost3[i] = current_min;
    }
  }

  if (changed)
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
