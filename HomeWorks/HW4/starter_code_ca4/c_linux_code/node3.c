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

/* Direct link costs from node 3 to other nodes */
int connectcosts3[4] = { 7, 999, 2, 0 };

struct distance_table 
{
  int costs[4][4];
} dt3;

/* Minimum costs from node 3 to all nodes */
int mincost3[4];

/* Forward declarations */
void tolayer2();
void printdt3();
void computeMinCosts3();
void sendUpdates3();

/* Helper function to compute minimum costs from distance table */
void computeMinCosts3() {
  int i, j;
  for (i = 0; i < 4; i++) {
    mincost3[i] = 999;
    for (j = 0; j < 4; j++) {
      if (dt3.costs[i][j] < mincost3[i]) {
        mincost3[i] = dt3.costs[i][j];
      }
    }
  }
  mincost3[3] = 0; /* Cost to self is always 0 */
}

/* Helper function to send distance vector to all neighbors */
void sendUpdates3() {
  struct rtpkt pkt;
  int i;
  
  pkt.sourceid = 3;
  for (i = 0; i < 4; i++) {
    pkt.mincost[i] = mincost3[i];
  }
  
  /* Send to neighbor 0 */
  pkt.destid = 0;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 3 sends packet to node 0 with: %d %d %d %d\n",
         clocktime, mincost3[0], mincost3[1], mincost3[2], mincost3[3]);
  
  /* Node 3 is NOT connected to node 1 (cost 999) so don't send */
  
  /* Send to neighbor 2 */
  pkt.destid = 2;
  tolayer2(pkt);
  printf("  At time t=%.3f, node 3 sends packet to node 2 with: %d %d %d %d\n",
         clocktime, mincost3[0], mincost3[1], mincost3[2], mincost3[3]);
}

/* students to write the following two routines, and maybe some others */

void rtinit3() 
{
  int i, j;
  
  printf("rtinit3 called at time t=%.3f\n", clocktime);
  
  /* Initialize distance table with infinity (999) */
  for (i = 0; i < 4; i++) {
    for (j = 0; j < 4; j++) {
      dt3.costs[i][j] = 999;
    }
  }
  
  /* Initialize direct link costs */
  /* costs[dest][via] - cost to reach 'dest' via 'via' */
  dt3.costs[0][0] = 7;    /* Cost to 0 via 0 = direct cost 7 */
  /* dt3.costs[1][1] = 999; Node 1 is not directly connected */
  dt3.costs[2][2] = 2;    /* Cost to 2 via 2 = direct cost 2 */
  dt3.costs[3][3] = 0;    /* Cost to self is 0 */
  
  /* Compute initial minimum costs */
  computeMinCosts3();
  
  printf("  Initial distance table at node 3:\n");
  printdt3(&dt3);
  
  /* Send initial distance vector to all neighbors */
  sendUpdates3();
}


void rtupdate3(rcvdpkt)
  struct rtpkt *rcvdpkt;
  
{
  int src, i;
  int updated = 0;
  int oldmincost[4];
  int linkcost;
  
  src = rcvdpkt->sourceid;
  
  printf("rtupdate3 called at time t=%.3f, received packet from node %d\n", 
         clocktime, src);
  printf("  Received distance vector: %d %d %d %d\n",
         rcvdpkt->mincost[0], rcvdpkt->mincost[1], 
         rcvdpkt->mincost[2], rcvdpkt->mincost[3]);
  
  /* Save old minimum costs for comparison */
  for (i = 0; i < 4; i++) {
    oldmincost[i] = mincost3[i];
  }
  
  /* Get the direct link cost to the source node */
  linkcost = connectcosts3[src];
  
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
    
    if (dt3.costs[i][src] != newcost) {
      dt3.costs[i][src] = newcost;
      updated = 1;
    }
  }
  
  /* Recompute minimum costs */
  computeMinCosts3();
  
  printf("  Distance table at node 3 after update:\n");
  printdt3(&dt3);
  
  /* Check if any minimum cost changed */
  for (i = 0; i < 4; i++) {
    if (mincost3[i] != oldmincost[i]) {
      printf("  Minimum cost to node %d changed from %d to %d\n", 
             i, oldmincost[i], mincost3[i]);
    }
  }
  
  /* If minimum costs changed, send updates to neighbors */
  {
    int mincostChanged = 0;
    for (i = 0; i < 4; i++) {
      if (mincost3[i] != oldmincost[i]) {
        mincostChanged = 1;
        break;
      }
    }
    if (mincostChanged == 1) {
      printf("  Sending updated distance vector to neighbors\n");
      sendUpdates3();
    } else if (updated == 1) {
      printf("  Distance table updated but minimum costs unchanged, not sending updates\n");
    } else {
      printf("  No changes to distance table\n");
    }
  }
}


void printdt3(dtptr)
  struct distance_table *dtptr;
  
{
  printf("             via     \n");
  printf("   D3 |    0     2 \n");
  printf("  ----|-----------\n");
  printf("     0|  %3d   %3d\n",dtptr->costs[0][0], dtptr->costs[0][2]);
  printf("dest 1|  %3d   %3d\n",dtptr->costs[1][0], dtptr->costs[1][2]);
  printf("     2|  %3d   %3d\n",dtptr->costs[2][0], dtptr->costs[2][2]);

}







