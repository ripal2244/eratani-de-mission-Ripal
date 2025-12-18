{{ config(materialized="table", alias="agriculture_metrics_daily") }}

with fact as (
  select * from {{ ref('fact_farm_production') }}
),
by_crop_season as (
  select
    current_date as metric_date,
    crop_type,
    season,
    sum(yield_tons) as total_yield_tons,
    sum(yield_tons) / nullif(sum(farm_area_acres), 0) as yield_per_acre,
    sum(yield_tons) / nullif(sum(fertilizer_used_tons), 0) as fertilizer_efficiency,
    sum(yield_tons) / nullif(sum(water_usage_cubic_meters), 0) as water_productivity
  from fact
  group by 1,2,3
),
top3_crops as (
  select
    current_date as metric_date,
    crop_type,
    (sum(yield_tons) / nullif(sum(farm_area_acres), 0)) as yield_per_acre,
    dense_rank() over (order by (sum(yield_tons) / nullif(sum(farm_area_acres), 0)) desc) as rnk
  from fact
  group by 1,2
),
top3_irrigation as (
  select
    current_date as metric_date,
    irrigation_type,
    avg(yield_tons) as avg_yield_tons,
    dense_rank() over (order by avg(yield_tons) desc) as rnk
  from fact
  group by 1,2
)
select
  metric_date,
  'by_crop_season' as metric_group,
  crop_type,
  season,
  total_yield_tons,
  yield_per_acre,
  fertilizer_efficiency,
  water_productivity,
  null::text as irrigation_type,
  null::int as rank
from by_crop_season

union all

select
  metric_date,
  'top3_crops_by_yield_per_acre' as metric_group,
  crop_type,
  null as season,
  null as total_yield_tons,
  yield_per_acre,
  null as fertilizer_efficiency,
  null as water_productivity,
  null as irrigation_type,
  rnk as rank
from top3_crops
where rnk <= 3

union all

select
  metric_date,
  'top3_irrigation_methods_by_avg_yield' as metric_group,
  null as crop_type,
  null as season,
  null as total_yield_tons,
  null as yield_per_acre,
  null as fertilizer_efficiency,
  null as water_productivity,
  irrigation_type,
  rnk as rank
from top3_irrigation
where rnk <= 3

