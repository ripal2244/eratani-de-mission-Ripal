select
  farm_id,
  crop_type,
  farm_area_acres::numeric as farm_area_acres,
  irrigation_type,
  fertilizer_used_tons::numeric as fertilizer_used_tons,
  pesticide_used_kg::numeric as pesticide_used_kg,
  yield_tons::numeric as yield_tons,
  soil_type,
  season,
  water_usage_cubic_meters::numeric as water_usage_cubic_meters
from staging.agriculture_dataset_stg

