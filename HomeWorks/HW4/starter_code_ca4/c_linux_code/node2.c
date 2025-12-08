#include <stdio.h>

struct rtpkt
{
  int sourceid;   /* id of sending router sending this pkt */
  int destid;     /* id of router to which pkt being sent
                     (must be an immediate neighbor) */
  int mincost[4]; /* min cost to node 0 ... 3 */
};

extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;

/* Direct link costs from node 2 to other nodes */
int connectcosts2[4] = {3, 1, 0, 2};

struct distance_table
{
  int costs[4][4];
} dt2;

/* Minimum costs from node 2 to all nodes */
int mincost2[4];

/* Forward declarations */
void tolayer2();
void printdt2();
void computeMinCosts2();
void sendUpdates2();

/* Helper function to compute minimum costs from distance table */
void computeMinCosts2()
{
  int i, j;
  for (i = 0; i < 4; i++)
  {
    mincost2[i] = 999;
    for (j = 0; j < 4; j++)
    {
      if (dt2.costs[i][j] < mincost2[i])
      {
        mincost2[i] = dt2.costs[i][j];
      }
    }
  }
  mincost2[2] = 0; /* Cost to self is always 0 */
}

/* Helper function to send distance vector to all neighbors */
void sendUpdates2()
{
  struct rtpkt pkt;
  int i;

  pkt.sourceid = 2;
  for (i = 0; i < 4; i++)
  {
    pkt.mincost[i] = mincost2[i];
  }

  /* Send to neighbor 0 */
  pkt.destid = 0;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 2 sends packet to node 0 with: %d %d %d %d\n",
         clocktime, mincost2[0], mincost2[1], mincost2[2], mincost2[3]);

  /* Send to neighbor 1 */
  pkt.destid = 1;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 2 sends packet to node 1 with: %d %d %d %d\n",
         clocktime, mincost2[0], mincost2[1], mincost2[2], mincost2[3]);

  /* Send to neighbor 3 */
  pkt.destid = 3;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 2 sends packet to node 3 with: %d %d %d %d\n",
         clocktime, mincost2[0], mincost2[1], mincost2[2], mincost2[3]);
}

/* students to write the following two routines, and maybe some others */

void rtinit2()
{
  int i, j;

  printf("rtinit2 called at time t=%.3f\n", clocktime);

  /* Initialize distance table with infinity (999) */
  for (i = 0; i < 4; i++)
  {
    for (j = 0; j < 4; j++)
    {
      dt2.costs[i][j] = 999;
    }
  }

  /* Initialize direct link costs */
  /* costs[dest][via] - cost to reach 'dest' via 'via' */
  dt2.costs[0][0] = 3; /* Cost to 0 via 0 = direct cost 3 */
  dt2.costs[1][1] = 1; /* Cost to 1 via 1 = direct cost 1 */
  dt2.costs[2][2] = 0; /* Cost to self is 0 */
  dt2.costs[3][3] = 2; /* Cost to 3 via 3 = direct cost 2 */

  /* Compute initial minimum costs */
  computeMinCosts2();

  printf("  Initial distance table at node 2:\n");
  printdt2(&dt2);

  /* Send initial distance vector to all neighbors */
  sendUpdates2();
}

void rtupdate2(rcvdpkt) struct rtpkt *rcvdpkt;

{
  int src, i;
  int updated = 0;
  int oldmincost[4];
  int linkcost;

  src = rcvdpkt->sourceid;

  printf("rtupdate2 called at time t=%.3f, received packet from node %d\n",
         clocktime, src);
  printf("  Received distance vector: %d %d %d %d\n",
         rcvdpkt->mincost[0], rcvdpkt->mincost[1],
         rcvdpkt->mincost[2], rcvdpkt->mincost[3]);

  /* Save old minimum costs for comparison */
  for (i = 0; i < 4; i++)
  {
    oldmincost[i] = mincost2[i];
  }

  /* Get the direct link cost to the source node */
  linkcost = connectcosts2[src];

  /* If source is not a direct neighbor, ignore */
  if (linkcost >= 999)
  {
    printf("  Ignoring packet from non-neighbor\n");
    return;
  }

  /* Update distance table for all destinations via source node */
  for (i = 0; i < 4; i++)
  {
    int newcost = linkcost + rcvdpkt->mincost[i];
    if (newcost < 0)
      newcost = 999;
    if (newcost > 999)
      newcost = 999;

    if (dt2.costs[i][src] != newcost)
    {
      dt2.costs[i][src] = newcost;
      updated = 1;
    }
  }

  /* Recompute minimum costs */
  computeMinCosts2();

  printf("  Distance table at node 2 after update:\n");
  printdt2(&dt2);

  /* Check if any minimum cost changed */
  for (i = 0; i < 4; i++)
  {
    if (mincost2[i] != oldmincost[i])
    {
      printf("  Minimum cost to node %d changed from %d to %d\n",
             i, oldmincost[i], mincost2[i]);
    }
  }

  /* If minimum costs changed, send updates to neighbors */
  {
    int mincostChanged = 0;
    for (i = 0; i < 4; i++)
    {
      if (mincost2[i] != oldmincost[i])
      {
        mincostChanged = 1;
        break;
      }
    }
    if (mincostChanged == 1)
    {
      printf("  Sending updated distance vector to neighbors\n");
      sendUpdates2();
    }
    else if (updated == 1)
    {
      printf("  Distance table updated but minimum costs unchanged, not sending updates\n");
    }
    else
    {
      printf("  No changes to distance table\n");
    }
  }
}

void printdt2(dtptr) struct distance_table *dtptr;

{
  printf("                via     \n");
  printf("   D2 |    0     1    3 \n");
  printf("  ----|-----------------\n");
  printf("     0|  %3d   %3d   %3d\n", dtptr->costs[0][0],
         dtptr->costs[0][1], dtptr->costs[0][3]);
  printf("dest 1|  %3d   %3d   %3d\n", dtptr->costs[1][0],
         dtptr->costs[1][1], dtptr->costs[1][3]);
  printf("     3|  %3d   %3d   %3d\n", dtptr->costs[3][0],
         dtptr->costs[3][1], dtptr->costs[3][3]);
}
