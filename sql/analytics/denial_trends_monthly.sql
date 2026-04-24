-- Monthly denial rate trend by line of business
select
    date_trunc('month', service_date)          as service_month,
    line_of_business,
    count(*)                                   as claims,
    sum(is_denied)                             as denials,
    round(sum(is_denied)::float / count(*) * 100, 2) as denial_rate_pct
from analytics.fct_claims
where service_date >= dateadd('month', -12, current_date)
group by 1, 2
order by 1, 2;
