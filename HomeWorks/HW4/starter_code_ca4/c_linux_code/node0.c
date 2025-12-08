#include <stdio.h>

struct rtpkt
{
  int sourceid;   /* id of sending router sending this pkt */
  int destid;     /* id of router to which pkt being sent */
  int mincost[4]; /* min cost to node 0 ... 3 */
};

extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;

/* Global variables for Node 0 (File Scope) */
struct distance_table
{
  int costs[4][4];
} dt0;

/* Direct link costs to neighbors */
int connectcosts0[4] = {0, 1, 3, 7};
int mincost0[4];

/* Forward declarations */
void tolayer2(struct rtpkt packet);
void printdt0(struct distance_table *dtptr);

/* Helper to calculate minimum costs based on current table */
void computeMinCosts0()
{
  int i, j;
  for (i = 0; i < 4; i++)
  {
    int min = 999;
    for (j = 0; j < 4; j++)
    {
      if (dt0.costs[i][j] < min)
      {
        min = dt0.costs[i][j];
      }
    }
    mincost0[i] = min;
  }
}

/* Helper to send updates to neighbors */
void sendUpdate0()
{
  struct rtpkt pkt;
  int i;

  pkt.sourceid = 0;
  for (i = 0; i < 4; i++)
    pkt.mincost[i] = mincost0[i];

  /* Send to neighbors 1, 2, 3 */
  pkt.destid = 1;
  tolayer2(pkt);
  pkt.destid = 2;
  tolayer2(pkt);
  pkt.destid = 3;
  tolayer2(pkt);

  if (TRACE > 1)
    printf("At time t=%.3f, node 0 sending updates.\n", clocktime);
}

void rtinit0()
{
  int i, j;
  printf("rtinit0 called at t=%.3f\n", clocktime);

  /* Initialize distance table with infinity */
  for (i = 0; i < 4; i++)
  {
    for (j = 0; j < 4; j++)
    {
      dt0.costs[i][j] = 999;
    }
  }

  /* Initialize direct costs (diagonal of the table logic or direct neighbors) */
  /* We assume column 0 is via 0, column 1 via 1, etc. */
  dt0.costs[0][0] = 0;
  dt0.costs[1][1] = 1;
  dt0.costs[2][2] = 3;
  dt0.costs[3][3] = 7;

  computeMinCosts0();
  sendUpdate0();
}

void rtupdate0(struct rtpkt *rcvdpkt)
{
  int src = rcvdpkt->sourceid;
  int i;
  int changed = 0;

  if (TRACE > 1)
  {
    printf("rtupdate0 called at t=%.3f. Received pkt from %d\n", clocktime, src);
  }
  for (i = 0; i < 4; i++)
  {
    int new_cost = connectcosts0[src] + rcvdpkt->mincost[i];
    if (new_cost > 999)
      new_cost = 999;

    if (dt0.costs[i][src] != new_cost)
    {
      dt0.costs[i][src] = new_cost;
    }
  }
  for (i = 0; i < 4; i++)
  {
    int current_min = 999;
    int j;
    for (j = 0; j < 4; j++)
    {
      if (dt0.costs[i][j] < current_min)
        current_min = dt0.costs[i][j];
    }

    if (current_min != mincost0[i])
    {
      changed = 1;
      mincost0[i] = current_min;
    }
  }
  if (changed)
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
  printf("  ----|-----------------\n");
  printf("     1|  %3d   %3d   %3d\n", dtptr->costs[1][1], dtptr->costs[1][2], dtptr->costs[1][3]);
  printf("dest 2|  %3d   %3d   %3d\n", dtptr->costs[2][1], dtptr->costs[2][2], dtptr->costs[2][3]);
  printf("     3|  %3d   %3d   %3d\n", dtptr->costs[3][1], dtptr->costs[3][2], dtptr->costs[3][3]);
}

/* Bonus Part: Link Handler */
void linkhandler0(int linkid, int newcost)
{
  int i;
  int old_link_cost = connectcosts0[linkid];
  int changed = 0;
  printf("linkhandler0 called at t=%.3f. Link %d cost changed from %d to %d\n",
         clocktime, linkid, old_link_cost, newcost);
  connectcosts0[linkid] = newcost;
  for (i = 0; i < 4; i++)
  {
    if (dt0.costs[i][linkid] != 999)
    {
      dt0.costs[i][linkid] = dt0.costs[i][linkid] - old_link_cost + newcost;
    }
    if (i == linkid)
      dt0.costs[i][linkid] = newcost;
  }

  /* Recompute min costs */
  for (i = 0; i < 4; i++)
  {
    int current_min = 999;
    int j;
    for (j = 0; j < 4; j++)
    {
      if (dt0.costs[i][j] < current_min)
        current_min = dt0.costs[i][j];
    }
    if (current_min != mincost0[i])
    {
      changed = 1;
      mincost0[i] = current_min;
    }
  }

  if (changed)
    sendUpdate0();
}
