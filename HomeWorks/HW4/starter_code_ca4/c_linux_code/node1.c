#include <stdio.h>

struct rtpkt {
  int sourceid;       /* id of sending router sending this pkt */
  int destid;         /* id of router to which pkt being sent 
                         (must be an immediate neighbor) */
  int mincost[4];    /* min cost to node 0 ... 3 */
  };


extern int TRACE;
extern int YES;
extern int NO;
extern float clocktime;

/* Direct link costs from node 1 to other nodes */
int connectcosts1[4] = { 1, 0, 1, 999 };

struct distance_table 
{
  int costs[4][4];
} dt1;

/* Minimum costs from node 1 to all nodes */
int mincost1[4];

/* Forward declarations */
void tolayer2();
void printdt1();
void computeMinCosts1();
void sendUpdates1();

/* Helper function to compute minimum costs from distance table */
void computeMinCosts1() {
  int i, j;
  for (i = 0; i < 4; i++) {
    mincost1[i] = 999;
    for (j = 0; j < 4; j++) {
      if (dt1.costs[i][j] < mincost1[i]) {
        mincost1[i] = dt1.costs[i][j];
      }
    }
  }
  mincost1[1] = 0; /* Cost to self is always 0 */
}

/* Helper function to send distance vector to all neighbors */
void sendUpdates1() {
  struct rtpkt pkt;
  int i;
  
  pkt.sourceid = 1;
  for (i = 0; i < 4; i++) {
    pkt.mincost[i] = mincost1[i];
  }
  
  /* Send to neighbor 0 */
  pkt.destid = 0;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 1 sends packet to node 0 with: %d %d %d %d\n",
         clocktime, mincost1[0], mincost1[1], mincost1[2], mincost1[3]);
  
  /* Send to neighbor 2 */
  pkt.destid = 2;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 1 sends packet to node 2 with: %d %d %d %d\n",
         clocktime, mincost1[0], mincost1[1], mincost1[2], mincost1[3]);
  
  /* Node 1 is NOT connected to node 3 (cost 999) so don't send */
}


/* students to write the following two routines, and maybe some others */


void rtinit1() 
{
  int i, j;
  
  printf("rtinit1 called at time t=%.3f\n", clocktime);
  
  /* Initialize distance table with infinity (999) */
  for (i = 0; i < 4; i++) {
    for (j = 0; j < 4; j++) {
      dt1.costs[i][j] = 999;
    }
  }
  
  /* Initialize direct link costs */
  /* costs[dest][via] - cost to reach 'dest' via 'via' */
  dt1.costs[0][0] = 1;    /* Cost to 0 via 0 = direct cost 1 */
  dt1.costs[1][1] = 0;    /* Cost to self is 0 */
  dt1.costs[2][2] = 1;    /* Cost to 2 via 2 = direct cost 1 */
  /* dt1.costs[3][3] = 999; Node 3 is not directly connected */
  
  /* Compute initial minimum costs */
  computeMinCosts1();
  
  printf("  Initial distance table at node 1:\n");
  printdt1(&dt1);
  
  /* Send initial distance vector to all neighbors */
  sendUpdates1();
}


void rtupdate1(rcvdpkt)
  struct rtpkt *rcvdpkt;
  
{
  int src, i;
  int updated = 0;
  int oldmincost[4];
  int linkcost;
  
  src = rcvdpkt->sourceid;
  
  printf("rtupdate1 called at time t=%.3f, received packet from node %d\n", 
         clocktime, src);
  printf("  Received distance vector: %d %d %d %d\n",
         rcvdpkt->mincost[0], rcvdpkt->mincost[1], 
         rcvdpkt->mincost[2], rcvdpkt->mincost[3]);
  
  /* Save old minimum costs for comparison */
  for (i = 0; i < 4; i++) {
    oldmincost[i] = mincost1[i];
  }
  
  /* Get the direct link cost to the source node */
  linkcost = connectcosts1[src];
  
  /* If source is not a direct neighbor, ignore */
  if (linkcost >= 999) {
    printf("  Ignoring packet from non-neighbor\n");
    return;
  }
  
  /* Update distance table for all destinations via source node */
  for (i = 0; i < 4; i++) {
    int newcost = linkcost + rcvdpkt->mincost[i];
    if (newcost < 0) newcost = 999;
    if (newcost > 999) newcost = 999;
    
    if (dt1.costs[i][src] != newcost) {
      dt1.costs[i][src] = newcost;
      updated = 1;
    }
  }
  
  /* Recompute minimum costs */
  computeMinCosts1();
  
  printf("  Distance table at node 1 after update:\n");
  printdt1(&dt1);
  
  /* Check if any minimum cost changed */
  for (i = 0; i < 4; i++) {
    if (mincost1[i] != oldmincost[i]) {
      printf("  Minimum cost to node %d changed from %d to %d\n", 
             i, oldmincost[i], mincost1[i]);
    }
  }
  
  /* If minimum costs changed, send updates to neighbors */
  {
    int mincostChanged = 0;
    for (i = 0; i < 4; i++) {
      if (mincost1[i] != oldmincost[i]) {
        mincostChanged = 1;
        break;
      }
    }
    if (mincostChanged == 1) {
      printf("  Sending updated distance vector to neighbors\n");
      sendUpdates1();
    } else if (updated == 1) {
      printf("  Distance table updated but minimum costs unchanged, not sending updates\n");
    } else {
      printf("  No changes to distance table\n");
    }
  }
}


void printdt1(dtptr)
  struct distance_table *dtptr;
  
{
  printf("             via   \n");
  printf("   D1 |    0     2 \n");
  printf("  ----|-----------\n");
  printf("     0|  %3d   %3d\n",dtptr->costs[0][0], dtptr->costs[0][2]);
  printf("dest 2|  %3d   %3d\n",dtptr->costs[2][0], dtptr->costs[2][2]);
  printf("     3|  %3d   %3d\n",dtptr->costs[3][0], dtptr->costs[3][2]);

}



void linkhandler1(linkid, newcost)   
int linkid, newcost;   
/* called when cost from 1 to linkid changes from current value to newcost*/
/* You can leave this routine empty if you're an undergrad. If you want */
/* to use this routine, you'll need to change the value of the LINKCHANGE */
/* constant definition in prog3.c from 0 to 1 */
	
{
  int i;
  int oldmincost[4];
  int updated = 0;
  
  printf("linkhandler1 called at time t=%.3f: link to %d changed to cost %d\n",
         clocktime, linkid, newcost);
  
  /* Save old minimum costs */
  for (i = 0; i < 4; i++) {
    oldmincost[i] = mincost1[i];
  }
  
  /* Update the direct link cost */
  connectcosts1[linkid] = newcost;
  
  /* Update direct cost entry */
  dt1.costs[linkid][linkid] = newcost;
  
  /* Recalculate all costs that go through linkid */
  for (i = 0; i < 4; i++) {
    if (i != linkid && dt1.costs[i][linkid] != 999) {
      int old_linkcost = oldmincost[linkid];
      int neighbors_cost_to_i = dt1.costs[i][linkid] - old_linkcost;
      if (neighbors_cost_to_i >= 0) {
        dt1.costs[i][linkid] = newcost + neighbors_cost_to_i;
      }
    }
  }
  
  /* Recompute minimum costs */
  computeMinCosts1();
  
  printf("  Distance table at node 1 after link change:\n");
  printdt1(&dt1);
  
  /* Check if minimum costs changed */
  for (i = 0; i < 4; i++) {
    if (mincost1[i] != oldmincost[i]) {
      printf("  Minimum cost to node %d changed from %d to %d\n",
             i, oldmincost[i], mincost1[i]);
      updated = 1;
    }
  }
  
  /* Send updates if costs changed */
  if (updated == 1) {
    printf("  Sending updated distance vector to neighbors\n");
    sendUpdates1();
  }
}


