-- q1
SELECT count(*) FROM orders_f;
-- q2
SELECT city, round(sum(gmv-refunded),2) net_gmv FROM orders_f WHERE post GROUP BY 1 ORDER BY 2 DESC;
-- q3
SELECT round(100.0*avg((period='night')::INT),2) FROM orders_f WHERE post;
-- q4
SELECT period, round(avg(gmv),2) FROM orders_f WHERE post GROUP BY 1 ORDER BY 1;
-- q5
SELECT period, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) FROM orders_f WHERE post GROUP BY 1 ORDER BY 1;
-- q6
SELECT period, round((sum(net_revenue-rider_cost-7)
   - CASE WHEN period='night' THEN (SELECT sum(cost) FROM night_cost) ELSE 0 END)/count(*),2)
FROM orders_f WHERE post GROUP BY 1 ORDER BY 1;
-- q7
SELECT o.city, round((sum(net_revenue-rider_cost-7)-any_value(n.cost))/count(*),2) cm
FROM orders_f o JOIN night_cost n USING(city) WHERE post AND period='night' GROUP BY 1 ORDER BY 2;
-- q8
SELECT round(100.0*avg((n>=2)::INT),2) FROM (SELECT customer_id, count(*) n FROM orders_f WHERE post AND period='night' GROUP BY 1);
-- q9
SELECT period, round(100.0*sum(refunded)/sum(gmv),3) FROM orders_f WHERE post GROUP BY 1 ORDER BY 1;
-- q10
SELECT (SELECT count(*) FROM typed)-(SELECT count(*) FROM dedup);
-- q11
SELECT count(*) FROM raw WHERE source_system='legacy_pos';
-- q12
SELECT experiment_group, count(*) users, sum(coalesce(n,0)) night_orders, avg(coalesce(n,0)) per_user
FROM experiment a LEFT JOIN (SELECT customer_id, count(*) n FROM orders_f WHERE post AND period='night' GROUP BY 1) x USING(customer_id)
GROUP BY 1 ORDER BY 1;
