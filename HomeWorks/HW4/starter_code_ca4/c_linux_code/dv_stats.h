#ifndef DV_STATS_H
#define DV_STATS_H

extern int stats_pkts_sent;
extern int stats_pkts_rcvd;
extern int stats_updates_suppressed;
extern int stats_link_changes;
extern int stats_table_dumps;

static inline void stats_count_sent(int n)
{
  stats_pkts_sent += n;
}

static inline void stats_count_rcvd(int n)
{
  stats_pkts_rcvd += n;
}

static inline void stats_count_suppressed(int n)
{
  stats_updates_suppressed += n;
}

static inline void stats_count_link_change(void)
{
  stats_link_changes += 1;
}

static inline void stats_count_dump(void)
{
  stats_table_dumps += 1;
}

#endif /* DV_STATS_H */
