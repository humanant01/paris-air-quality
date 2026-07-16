select
    Samplingpoint as sampling_point,
    Pollutant as pollutant_code,
    Start as measurement_start,
    `End` as measurement_end,
    case
        when Value < 0 then 0
        else Value
    end as pm25_ug_m3,
    Unit as unit,
    AggType as agg_type,
    Validity as validity,
    Verification as verification

from {{ source('eea', 'pm25_fr_raw') }}