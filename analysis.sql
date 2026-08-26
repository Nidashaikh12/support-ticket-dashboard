-- ============================================================
-- analysis.sql
-- Customer Support Ticket Dashboard — SQL analysis queries
-- Table: support_tickets  (see data/support_tickets.csv)
-- Run against SQLite: sqlite3 support.db < load_and_run.sql
-- or copy individual queries into any SQL client after loading the CSV.
-- ============================================================

-- 1. Overall KPIs: total tickets, resolved tickets, avg resolution time,
--    SLA compliance rate
SELECT
    COUNT(*)                                                   AS total_tickets,
    SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END)       AS resolved_tickets,
    ROUND(AVG(resolution_hours), 2)                            AS avg_resolution_hours,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 0 THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END), 0), 1)
                                                                AS sla_compliance_pct
FROM support_tickets;


-- 2. Ticket volume and SLA breach rate by category
--    (mirrors "document and analyze call logs to spot most occurring trends")
SELECT
    category,
    COUNT(*)                                                    AS ticket_count,
    ROUND(AVG(resolution_hours), 2)                             AS avg_resolution_hours,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 1)              AS breach_rate_pct
FROM support_tickets
WHERE status = 'Resolved'
GROUP BY category
ORDER BY ticket_count DESC;


-- 3. Agent performance leaderboard: volume handled, avg resolution time,
--    SLA compliance, average CSAT
SELECT
    agent,
    COUNT(*)                                                    AS tickets_handled,
    ROUND(AVG(resolution_hours), 2)                             AS avg_resolution_hours,
    ROUND(100.0 * SUM(CASE WHEN sla_breached = 0 THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                                 AS sla_compliance_pct,
    ROUND(AVG(csat_score), 2)                                   AS avg_csat
FROM support_tickets
WHERE status = 'Resolved'
GROUP BY agent
ORDER BY sla_compliance_pct DESC;


-- 4. Monthly ticket volume trend (for spotting seasonal spikes)
SELECT
    strftime('%Y-%m', created_at)                               AS month,
    COUNT(*)                                                    AS tickets_created
FROM support_tickets
GROUP BY month
ORDER BY month;


-- 5. Priority mix vs SLA breach rate — does higher priority actually
--    get resolved faster / more reliably within SLA?
SELECT
    priority,
    COUNT(*)                                                    AS ticket_count,
    ROUND(AVG(resolution_hours), 2)                             AS avg_resolution_hours,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 1)              AS breach_rate_pct
FROM support_tickets
WHERE status = 'Resolved'
GROUP BY priority
ORDER BY CASE priority
    WHEN 'Critical' THEN 1 WHEN 'High' THEN 2
    WHEN 'Medium' THEN 3 WHEN 'Low' THEN 4 END;


-- 6. Channel comparison: which intake channel (Email/Chat/Phone) has the
--    best resolution time and CSAT?
SELECT
    channel,
    COUNT(*)                                                    AS ticket_count,
    ROUND(AVG(resolution_hours), 2)                             AS avg_resolution_hours,
    ROUND(AVG(csat_score), 2)                                   AS avg_csat
FROM support_tickets
WHERE status = 'Resolved'
GROUP BY channel
ORDER BY avg_csat DESC;


-- 7. Currently open tickets that are already past their SLA target
--    (an "at-risk queue" — highest business value query in the set)
SELECT
    ticket_id, category, priority, channel, agent, created_at, sla_target_hours,
    ROUND((julianday('now') - julianday(created_at)) * 24, 1) AS hours_open
FROM support_tickets
WHERE status = 'Open'
  AND (julianday('now') - julianday(created_at)) * 24 > sla_target_hours
ORDER BY hours_open DESC;


-- 8. Top 3 recurring issue categories driving SLA breaches
--    (directly supports "identify red flags... in cases of untimely resolution")
SELECT
    category,
    SUM(sla_breached)                                           AS breaches,
    COUNT(*)                                                    AS total,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 1)              AS breach_rate_pct
FROM support_tickets
WHERE status = 'Resolved'
GROUP BY category
ORDER BY breaches DESC
LIMIT 3;
