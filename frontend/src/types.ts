export type Household = {
  id: number; household_code: string; state: string; city: string; discom: string;
  consumer_category: string; sanctioned_load: number; smart_meter_available: boolean;
  monthly_bill: number; monthly_consumption: number; consent_given: boolean;
}
export type Appliance = {
  id?: number; appliance_type: string; quantity: number; rated_power: number;
  average_operating_hours: number; operating_frequency: string; required_duration: number;
  preferred_start_time: string; preferred_end_time: string; is_flexible: boolean; is_essential: boolean;
}
export type Analysis = {
  id: number; baseline_daily_consumption: number; baseline_monthly_consumption: number;
  optimised_daily_consumption: number; optimised_monthly_consumption: number;
  baseline_monthly_cost: number; optimised_monthly_cost: number;
  estimated_energy_saved: number; estimated_cost_saved: number;
  energy_saving_percentage: number; cost_saving_percentage: number;
  recommendations: Array<{ recommendation_type: string; explanation: string; recommended_start_time: string; recommended_end_time: string; estimated_cost_saved: number }>;
}
