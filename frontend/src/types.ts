export type Site={id:string;name:string;region:string;latitude:number;longitude:number};
export type Profile={id:string;name:string;daily_kwh:number;pv_kwp:number;battery_kwh:number};
export type Config={sites:Site[];profiles:Profile[];timezone:string};
export type Scenario={site:string;profile:string;date:string;weather_mode:string;pv_kwp:number;battery_kwh:number;daily_kwh:number;initial_soc_pct:number;reserve_pct:number;efficiency:number;max_charge_kw:number;max_discharge_kw:number};
export type Hour={hour:number;timestamp:string;pv_kwh:number;demand_kwh:number;unmet_kwh:number;curtailed_kwh:number;battery_kwh:number;battery_pct:number;temperature_c:number;irradiance_wm2:number;cloud_pct:number;direct_kwh:number;discharge_output_kwh:number};
export type Summary={pv_kwh:number;demand_kwh:number;unmet_kwh:number;curtailed_kwh:number;coverage_pct:number;final_soc_pct:number;minimum_soc_pct:number;shortage_hours:number;risk:string;peak_solar_kw:number;peak_demand_kw:number;loss_kwh:number;direct_kwh:number;discharge_output_kwh:number};
export type Recommendation = {
  level: string;
  title: string;
  detail: string;
  shift?: { from_hour: number; to_hour: number; kwh: number } | null;
  storage?: {
    capacity_kwh: number;
    initial_soc_pct: number;
    avoided_kwh: number;
    remaining_kwh: number;
  } | null;
};
export type Forecast={site:Site;date:string;model_version:string;weather_source:string;weather_warning:string|null;target_provenance:string;disclaimer:string;summary:Summary;hourly:Hour[];recommendations:Recommendation[]};
export type Stats={mae:number;rmse:number;r2:number};
export type Task={selected:string;validation_candidates:Record<string,Stats>;test:Stats;hourly_mean_baseline_test:Stats;rows:{train:number;validation:number;test:number};unit:string};
export type Model={version:string;sklearn_version:string;dataset:string;provider:string;weather_rows:number;start:string;end:string;validation_start:string;test_start:string;target_provenance:string;solar:Task;demand:Task;warning:string};
export type Drift={method:string;reference:string;comparison:string;reference_rows:number;comparison_rows:number;drifted_features:number;features:{feature:string;psi:number;status:string;reference_mean:number;comparison_mean:number}[];note:string};