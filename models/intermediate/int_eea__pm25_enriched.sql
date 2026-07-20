select
    stg.sampling_point,
    stg.pollutant_code,
    codes.pollutant_name,
    codes.pollutant_label,
    stg.measurement_start,
    stg.measurement_end,
    stg.pm25_ug_m3,
    stg.unit,
    stg.agg_type,
    stg.validity,
    stg.verification
from {{ ref('stg_eea__pm25_fr') }} as stg
left join {{ ref('pollutant_codes') }} as codes
    on stg.pollutant_code = codes.pollutant_code