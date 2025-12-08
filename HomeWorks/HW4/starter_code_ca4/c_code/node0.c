#include <stdio.h>

extern struct rtpkt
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

struct distance_table
{
  int costs[4][4];
} dt0;

/* Direct link costs from node 0 to other nodes */
int connectcosts0[4] = {0, 1, 3, 7};

/* Minimum costs from node 0 to all nodes */
int mincost0[4];

/* Helper function to get minimum of two integers */
int min0(int a, int b)
{
  return (a < b) ? a : b;
}

/* Helper function to compute minimum costs from distance table */
void computeMinCosts0()
{
  int i, j;
  for (i = 0; i < 4; i++)
  {
    mincost0[i] = 999;
    for (j = 0; j < 4; j++)
    {
      if (dt0.costs[i][j] < mincost0[i])
      {
        mincost0[i] = dt0.costs[i][j];
      }
    }
  }
  mincost0[0] = 0; /* Cost to self is always 0 */
}

/* Helper function to send distance vector to all neighbors */
void sendUpdates0()
{
  struct rtpkt pkt;
  int i;

  pkt.sourceid = 0;
  for (i = 0; i < 4; i++)
  {
    pkt.mincost[i] = mincost0[i];
  }

  /* Send to neighbor 1 */
  pkt.destid = 1;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 0 sends packet to node 1 with: %d %d %d %d\n",
         clocktime, mincost0[0], mincost0[1], mincost0[2], mincost0[3]);

  /* Send to neighbor 2 */
  pkt.destid = 2;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 0 sends packet to node 2 with: %d %d %d %d\n",
         clocktime, mincost0[0], mincost0[1], mincost0[2], mincost0[3]);

  /* Send to neighbor 3 */
  pkt.destid = 3;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 0 sends packet to node 3 with: %d %d %d %d\n",
         clocktime, mincost0[0], mincost0[1], mincost0[2], mincost0[3]);
}

/* students to write the following two routines, and maybe some others */

void rtinit0()
{
  int i, j;

  printf("rtinit0 called at time t=%.3f\n", clocktime);

  /* Initialize distance table with infinity (999) */
  for (i = 0; i < 4; i++)
  {
    for (j = 0; j < 4; j++)
    {
      dt0.costs[i][j] = 999;
    }
  }

  /* Initialize direct link costs */
  /* costs[dest][via] - cost to reach 'dest' via 'via' */
  /* For direct neighbors, cost via themselves is the direct link cost */
  dt0.costs[0][0] = 0; /* Cost to self is 0 */
  dt0.costs[1][1] = 1; /* Cost to 1 via 1 = direct cost 1 */
  dt0.costs[2][2] = 3; /* Cost to 2 via 2 = direct cost 3 */
  dt0.costs[3][3] = 7; /* Cost to 3 via 3 = direct cost 7 */

  /* Compute initial minimum costs */
  computeMinCosts0();

  printf("  Initial distance table at node 0:\n");
  printdt0(&dt0);

  /* Send initial distance vector to all neighbors */
  sendUpdates0();
}

void rtupdate0(rcvdpkt) struct rtpkt *rcvdpkt;
{
  int src, i;
  int updated = NO;
  int oldmincost[4];
  int linkcost;

  src = rcvdpkt->sourceid;

  printf("rtupdate0 called at time t=%.3f, received packet from node %d\n",
         clocktime, src);
  printf("  Received distance vector: %d %d %d %d\n",
         rcvdpkt->mincost[0], rcvdpkt->mincost[1],
         rcvdpkt->mincost[2], rcvdpkt->mincost[3]);

  /* Save old minimum costs for comparison */
  for (i = 0; i < 4; i++)
  {
    oldmincost[i] = mincost0[i];
  }

  /* Get the direct link cost to the source node */
  linkcost = connectcosts0[src];

  /* Update distance table for all destinations via source node */
  for (i = 0; i < 4; i++)
  {
    int newcost = linkcost + rcvdpkt->mincost[i];
    if (newcost < 0)
      newcost = 999; /* Handle overflow */
    if (newcost > 999)
      newcost = 999;

    if (dt0.costs[i][src] != newcost)
    {
      dt0.costs[i][src] = newcost;
      updated = YES;
    }
  }

  /* Recompute minimum costs */
  computeMinCosts0();

  printf("  Distance table at node 0 after update:\n");
  printdt0(&dt0);

  /* Check if any minimum cost changed */
  for (i = 0; i < 4; i++)
  {
    if (mincost0[i] != oldmincost[i])
    {
      printf("  Minimum cost to node %d changed from %d to %d\n",
             i, oldmincost[i], mincost0[i]);
      updated = YES;
    }
  }

  /* If minimum costs changed, send updates to neighbors */
  if (updated == YES)
  {
    int mincostChanged = NO;
    for (i = 0; i < 4; i++)
    {
      if (mincost0[i] != oldmincost[i])
      {
        mincostChanged = YES;
        break;
      }
    }
    if (mincostChanged == YES)
    {
      printf("  Sending updated distance vector to neighbors\n");
      sendUpdates0();
    }
    else
    {
      printf("  Distance table updated but minimum costs unchanged, not sending updates\n");
    }
  }
  else
  {
    printf("  No changes to distance table\n");
  }
}

printdt0(dtptr) struct distance_table *dtptr;

{
  printf("                via     \n");
  printf("   D0 |    1     2    3 \n");
  printf("  ----|-----------------\n");
  printf("     1|  %3d   %3d   %3d\n", dtptr->costs[1][1],
         dtptr->costs[1][2], dtptr->costs[1][3]);
  printf("dest 2|  %3d   %3d   %3d\n", dtptr->costs[2][1],
         dtptr->costs[2][2], dtptr->costs[2][3]);
  printf("     3|  %3d   %3d   %3d\n", dtptr->costs[3][1],
         dtptr->costs[3][2], dtptr->costs[3][3]);
}

linkhandler0(linkid, newcost) int linkid, newcost;

/* called when cost from 0 to linkid changes from current value to newcost*/
/* You can leave this routine empty if you're an undergrad. If you want */
/* to use this routine, you'll need to change the value of the LINKCHANGE */
/* constant definition in prog3.c from 0 to 1 */

{
  int i, j;
  int oldmincost[4];
  int updated = NO;

  printf("linkhandler0 called at time t=%.3f: link to %d changed to cost %d\n",
         clocktime, linkid, newcost);

  /* Save old minimum costs */
  for (i = 0; i < 4; i++)
  {
    oldmincost[i] = mincost0[i];
  }

  /* Update the direct link cost */
  connectcosts0[linkid] = newcost;

  /* Recalculate all entries in the distance table that use this link */
  /* For entries going via linkid, we need to recalculate */
  /* dt0.costs[dest][linkid] = new direct cost to linkid + cost from linkid to dest */

  /* First, update direct cost entry */
  dt0.costs[linkid][linkid] = newcost;

  /* Recalculate all costs that go through linkid */
  /* We need to recalculate column 'linkid' in distance table */
  /* This requires knowing neighbor's distance vector, which we don't store */
  /* So we just update the direct link and let future updates fix the rest */

  /* Actually, we should recalculate based on what we know */
  /* For now, just update the direct link cost and recompute mins */
  for (i = 0; i < 4; i++)
  {
    if (i != linkid && dt0.costs[i][linkid] != 999)
    {
      /* The old cost via linkid was: old_linkcost + neighbor's cost to i */
      /* New cost should be: new_linkcost + neighbor's cost to i */
      /* Since we don't store neighbor's DV, we estimate the difference */
      int old_linkcost = oldmincost[linkid];
      int neighbors_cost_to_i = dt0.costs[i][linkid] - old_linkcost;
      if (neighbors_cost_to_i >= 0)
      {
        dt0.costs[i][linkid] = newcost + neighbors_cost_to_i;
      }
    }
  }

  /* Recompute minimum costs */
  computeMinCosts0();

  printf("  Distance table at node 0 after link change:\n");
  printdt0(&dt0);

  /* Check if minimum costs changed */
  for (i = 0; i < 4; i++)
  {
    if (mincost0[i] != oldmincost[i])
    {
      printf("  Minimum cost to node %d changed from %d to %d\n",
             i, oldmincost[i], mincost0[i]);
      updated = YES;
    }
  }

  /* Send updates if costs changed */
  if (updated == YES)
  {
    printf("  Sending updated distance vector to neighbors\n");
    sendUpdates0();
  }
}
