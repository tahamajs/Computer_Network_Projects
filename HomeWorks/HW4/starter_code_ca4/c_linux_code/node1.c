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
} dt1;

int connectcosts1[4] = {1, 0, 1, 999};
int mincost1[4];

void tolayer2(struct rtpkt packet);
void printdt1(struct distance_table *dtptr);

void computeMinCosts1()
{
  int i, j;
  for (i = 0; i < 4; i++)
  {
    int min = 999;
    for (j = 0; j < 4; j++)
    {
      if (dt1.costs[i][j] < min)
        min = dt1.costs[i][j];
    }
    mincost1[i] = min;
  }
}

void sendUpdate1()
{
  struct rtpkt pkt;
  int i;
  pkt.sourceid = 1;
  for (i = 0; i < 4; i++)
    pkt.mincost[i] = mincost1[i];

  /* Send to neighbors 0 and 2 only */
  pkt.destid = 0;
  tolayer2(pkt);
  pkt.destid = 2;
  tolayer2(pkt);
}

void rtinit1()
{
  int i, j;
  printf("rtinit1 called at t=%.3f\n", clocktime);

  for (i = 0; i < 4; i++)
  {
    for (j = 0; j < 4; j++)
      dt1.costs[i][j] = 999;
  }

  dt1.costs[0][0] = 1;
  dt1.costs[1][1] = 0;
  dt1.costs[2][2] = 1;
  /* Node 3 is 999 */

  computeMinCosts1();
  sendUpdate1();
}

void rtupdate1(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  int i;
  int changed = 0;

  if (TRACE > 1)
    printf("rtupdate1 called at t=%.3f. Received pkt from %d\n", clocktime, src);

  for (i = 0; i < 4; i++)
  {
    int new_cost = connectcosts1[src] + rcvdpkt->mincost[i];
    if (new_cost > 999)
      new_cost = 999;
    dt1.costs[i][src] = new_cost;
  }

  for (i = 0; i < 4; i++)
  {
    int current_min = 999;
    int j;
    for (j = 0; j < 4; j++)
    {
      if (dt1.costs[i][j] < current_min)
        current_min = dt1.costs[i][j];
    }
    if (current_min != mincost1[i])
    {
      changed = 1;
      mincost1[i] = current_min;
    }
  }

  if (changed)
  {
    if (TRACE > 1)
      printf("Node 1: Min costs changed, sending updates.\n");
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
  int old_link_cost = connectcosts1[linkid];
  int changed = 0;

  printf("linkhandler1 called at t=%.3f. Link %d cost changed from %d to %d\n",
         clocktime, linkid, old_link_cost, newcost);
  connectcosts1[linkid] = newcost;
  for (i = 0; i < 4; i++)
  {
    if (dt1.costs[i][linkid] != 999)
    {
      dt1.costs[i][linkid] = dt1.costs[i][linkid] - old_link_cost + newcost;
    }
    if (i == linkid)
      dt1.costs[i][linkid] = newcost;
  }

  for (i = 0; i < 4; i++)
  {
    int current_min = 999;
    int j;
    for (j = 0; j < 4; j++)
    {
      if (dt1.costs[i][j] < current_min)
        current_min = dt1.costs[i][j];
    }
    if (current_min != mincost1[i])
    {
      changed = 1;
      mincost1[i] = current_min;
    }
  }

  if (changed)
    sendUpdate1();
}
