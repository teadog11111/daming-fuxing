# HOI4 效果 / 触发器 / 修正器参考

本文件由 `tools/gen_game_reference.py` 从本地游戏文件中自动提取，用于脚本编写与校验。

## 一、常用效果（人工整理）

| 效果 | 说明 |
|---|---|
| `add_ideas` | 原版脚本中出现 2825 次 |
| `remove_ideas` | 原版脚本中出现 1321 次 |
| `add_timed_idea` | 原版脚本中出现 1596 次 |
| `add_political_power` | 原版脚本中出现 2291 次 |
| `add_stability` | 原版脚本中出现 2029 次 |
| `add_war_support` | 原版脚本中出现 1415 次 |
| `add_manpower` | 原版脚本中出现 487 次 |
| `add_equipment_to_stockpile` | 原版脚本中出现 1283 次 |
| `add_research_slot` | 原版脚本中出现 235 次 |
| `add_tech_bonus` | 原版脚本中出现 1817 次 |
| `add_state_claim` | 原版脚本中出现 1012 次 |
| `add_state_core` | 原版脚本中出现 450 次 |
| `add_core_of` | 原版脚本中出现 860 次 |
| `transfer_state` | 原版脚本中出现 1719 次 |
| `create_wargoal` | 原版脚本中出现 1771 次 |
| `puppet` | 原版脚本中出现 432 次 |
| `end_puppet` | 原版脚本中出现 31 次 |
| `release_puppet` | 原版脚本中出现 34 次 |
| `set_autonomy` | 原版脚本中出现 482 次 |
| `load_oob` | 原版脚本中出现 87 次 |
| `load_focus_tree` | 原版脚本中出现 53 次 |
| `complete_national_focus` | 原版脚本中出现 243 次 |
| `country_event` | 原版脚本中出现 13120 次 |
| `news_event` | 原版脚本中出现 1236 次 |
| `set_country_flag` | 原版脚本中出现 4161 次 |
| `clr_country_flag` | 原版脚本中出现 1867 次 |
| `set_variable` | 原版脚本中出现 2227 次 |
| `add_to_variable` | 原版脚本中出现 5344 次 |
| `subtract_from_variable` | 原版脚本中出现 185 次 |
| `set_technology` | 原版脚本中出现 440 次 |
| `add_intel` | 原版脚本中出现 1 次 |
| `add_opinion` | 原版脚本中出现 0 次 |
| `add_faction` | 原版脚本中出现 0 次 |
| `set_cosmetic_tag` | 原版脚本中出现 627 次 |
| `annex_country` | 原版脚本中出现 365 次 |
| `add_building_construction` | 原版脚本中出现 5020 次 |
| `add_resource` | 原版脚本中出现 639 次 |
| `every_owned_state` | 原版脚本中出现 507 次 |
| `random_owned_state` | 原版脚本中出现 442 次 |
| `every_country` | 原版脚本中出现 543 次 |
| `random_country` | 原版脚本中出现 324 次 |
| `add_army_experience` | 原版脚本中出现 0 次 |
| `army_experience` | 原版脚本中出现 595 次 |
| `navy_experience` | 原版脚本中出现 359 次 |
| `air_experience` | 原版脚本中出现 344 次 |

## 二、修正器白名单（从原版 ideas / traits / dynamic_modifiers 提取）

共 685 个，完整列表见 `modifiers.txt`。以下为前 120 个：

```
acclimatization_cold_climate_gain_factor
acclimatization_hot_climate_gain_factor
ace_effectiveness_factor
add
agency_upgrade_time
ai_badass_factor
ai_call_ally_desire_factor
ai_desired_divisions_factor
ai_focus_aggressive_factor
ai_focus_defense_factor
ai_focus_war_production_factor
ai_get_ally_desire_factor
ai_join_ally_desire_factor
air_accidents
air_accidents_factor
air_ace_bonuses_factor
air_ace_generation_chance_factor
air_advisor_cost_factor
air_agility_factor
air_attack_factor
air_bombing_targetting
air_carrier_night_penalty_reduction_factor
air_cas_efficiency
air_cas_present_factor
air_chief_cost_factor
air_detection
air_doctrine_cost_factor
air_equipment_upgrade_xp_cost
air_escort_efficiency
air_fuel_consumption_factor
air_home_defence_factor
air_intercept_efficiency
air_manpower_requirement_factor
air_maximum_speed_factor
air_mission_efficiency
air_mission_xp_gain_factor
air_nav_efficiency
air_night_penalty
air_power_projection_factor
air_range_factor
air_spirit_category_type_cost_factor
air_strategic_bomber_bombing_factor
air_strategic_bomber_night_penalty
air_superiority_bonus_in_combat
air_superiority_detect_factor
air_superiority_efficiency
air_training_xp_gain_factor
air_untrained_pilots_penalty_factor
air_volunteer_cap
air_weather_penalty
air_wing_xp_loss_when_killed_factor
aircraft_manufacturer_cost_factor
airforce_intel_factor
airforce_intel_to_others
allowed
always
amphibious_invasion
amphibious_invasion_defence
annex_cost_factor
any_controlled_state
any_enemy_country
army_advisor_cost_factor
army_armor_attack_factor
army_armor_defence_factor
army_armor_speed_factor
army_artillery_attack_factor
army_artillery_defence_factor
army_attack_against_major_factor
army_attack_factor
army_attack_speed_factor
army_bonus_air_superiority_factor
army_breakthrough_against_major_factor
army_chief_cost_factor
army_claim_attack_factor
army_claim_defence_factor
army_core_attack_factor
army_core_defence_factor
army_defence_against_major_factor
army_defence_factor
army_experience_from_volunteers
army_fuel_capacity_factor
army_fuel_consumption_factor
army_infantry_attack_factor
army_infantry_defence_factor
army_intel_factor
army_intel_to_others
army_leader_cost_factor
army_leader_start_attack_level
army_leader_start_defense_level
army_leader_start_level
army_leader_start_logistics_level
army_leader_start_planning_level
army_morale_factor
army_non_core_attack_factor
army_non_core_defence_factor
army_org
army_org_factor
army_org_regain
army_retreat_speed_factor
army_speed_factor
army_speed_factor_for_controller
army_spirit_category_type_cost_factor
army_strength_factor
attack_bonus_against
attack_bonus_against_cores
attrition
automatic_grant_medal_chance
autonomy_gain
autonomy_gain_global_factor
autonomy_gain_ll_to_overlord_factor
autonomy_gain_trade_factor
autonomy_gain_warscore_factor
autonomy_manpower_share
autonomy_manpower_share_from_subjects
base_fuel_gain_factor
boost_ideology_mission_factor
boost_resistance_factor
breakthrough_bonus_against
breakthrough_factor
bunker_max_level_terrain_limit
```

## 三、原版脚本中出现频率最高的键名（效果与触发器混合）

| 键名 | 次数 |
|---|---|
| `limit` | 30635 |
| `id` | 24440 |
| `modifier` | 22686 |
| `factor` | 19642 |
| `name` | 18044 |
| `custom_effect_tooltip` | 16946 |
| `icon` | 15690 |
| `available` | 15302 |
| `if` | 14664 |
| `cost` | 14524 |
| `original_tag` | 13538 |
| `picture` | 13254 |
| `option` | 13191 |
| `country_event` | 13120 |
| `focus` | 11988 |
| `prerequisite` | 11817 |
| `ai_will_do` | 11767 |
| `type` | 11384 |
| `completion_reward` | 11079 |
| `state` | 11071 |
| `relative_position_id` | 10982 |
| `search_filters` | 9691 |
| `allowed` | 9039 |
| `has_completed_focus` | 8878 |
| `base` | 8803 |
| `has_government` | 7858 |
| `hidden_effect` | 7841 |
| `desc` | 7421 |
| `title` | 7040 |
| `is_triggered_only` | 6734 |
| `ai_chance` | 6321 |
| `bypass` | 6233 |
| `controls_state` | 6194 |
| `target` | 6063 |
| `trigger` | 5916 |
| `available_if_capitulated` | 5849 |
| `has_country_flag` | 5757 |
| `tag` | 5728 |
| `always` | 5653 |
| `add_to_variable` | 5344 |
| `level` | 5327 |
| `add_building_construction` | 5020 |
| `instant_build` | 4814 |
| `visible` | 4517 |
| `set_country_flag` | 4161 |
| `cancel_if_invalid` | 4072 |
| `continue_if_invalid` | 4015 |
| `fire_only_once` | 4014 |
| `removal_cost` | 3838 |
| `allowed_civil_war` | 3720 |
| `is_subject` | 3677 |
| `has_dlc` | 3517 |
| `has_idea` | 3466 |
| `has_war_with` | 3434 |
| `is_in_faction_with` | 3413 |
| `value` | 3352 |
| `complete_effect` | 3308 |
| `add` | 3272 |
| `days` | 3263 |
| `ideology` | 3255 |
| `tooltip` | 3150 |
| `traits` | 3025 |
| `exists` | 3024 |
| `effect_tooltip` | 3019 |
| `mutually_exclusive` | 2948 |
| `else` | 2907 |
| `is_subject_of` | 2876 |
| `add_ideas` | 2825 |
| `add_extra_state_shared_building_slots` | 2743 |
| `check_variable` | 2733 |
| `is_core_of` | 2680 |
| `category` | 2536 |
| `owner` | 2405 |
| `building` | 2344 |
| `add_political_power` | 2291 |
| `uses` | 2290 |
| `else_if` | 2288 |
| `free_building_slots` | 2246 |
| `days_remove` | 2230 |
| `set_variable` | 2227 |
| `amount` | 2183 |
| `owns_state` | 2169 |
| `remove_effect` | 2168 |
| `hours` | 2117 |
| `infantry` | 2104 |
| `bonus` | 2068 |
| `is_controlled_by` | 2040 |
| `add_stability` | 2029 |
| `add_opinion_modifier` | 2006 |
| `is_fully_controlled_by` | 1977 |
| `character` | 1941 |
| `create_unit` | 1913 |
| `division` | 1913 |
| `clr_country_flag` | 1867 |
| `add_tech_bonus` | 1817 |
| `add_popularity` | 1775 |
| `create_wargoal` | 1771 |
| `priority` | 1764 |
| `transfer_state` | 1719 |
| `include_locked` | 1718 |
| `has_full_control_of_state` | 1666 |
| `province` | 1657 |
| `add_timed_idea` | 1596 |
| `has_state_flag` | 1576 |
| `popularity` | 1548 |
| `is_in_faction` | 1489 |
| `rule` | 1451 |
| `random_owned_controlled_state` | 1445 |
| `has_war` | 1428 |
| `add_war_support` | 1415 |
| `has_game_rule` | 1406 |
| `has_tech` | 1383 |
| `swap_ideas` | 1380 |
| `remove_idea` | 1372 |
| `add_idea` | 1372 |
| `remove_ideas` | 1321 |
| `expire` | 1305 |
| `add_equipment_to_stockpile` | 1283 |
| `has_global_flag` | 1281 |
| `is_faction_leader` | 1252 |

## 四、本模组自定义效果

- `MING_apply_god`
- `MING_god_awaken`

## 五、本模组自定义国家精神

- `CHI_ming_ancestral_blessing`
- `CHI_ming_imperial_guard`
- `CHI_ming_restored`
- `MAN_buff_air`
- `MAN_buff_army`
- `MAN_buff_build`
- `MAN_buff_eco`
- `MAN_buff_navy`
- `MAN_buff_politics`
- `MAN_buff_research`
- `MAN_idea_banner_cavalry`
- `MAN_idea_guanning_iron`
- `MAN_idea_suolun_riders`
- `MING_budget_air_dom`
- `MING_budget_army_dom`
- `MING_budget_balanced`
- `MING_budget_navy_dom`
- `MING_buff_air`
- `MING_buff_army`
- `MING_buff_build`
- `MING_buff_eco`
- `MING_buff_navy`
- `MING_buff_politics`
- `MING_buff_research`
- `MING_court_army_dom`
- `MING_court_balance`
- `MING_court_crown_dom`
- `MING_court_scholar_dom`
- `MING_god_i`
- `MING_god_ii`
- `MING_god_iii`
- `MING_god_iv`
- `MING_grand_review_buff`
- `MING_idea_abolish_treaties`
- `MING_idea_academy`
- `MING_idea_aerospace`
- `MING_idea_air_academy`
- `MING_idea_air_industry`
- `MING_idea_air_superiority`
- `MING_idea_american_aid`
- `MING_idea_ancient_script`
- `MING_idea_armor_corps`
- `MING_idea_artillery_doctrine`
- `MING_idea_asian_monroe`
- `MING_idea_bamboo_network`
- `MING_idea_buzhou`
- `MING_idea_cabinet`
- `MING_idea_canal`
- `MING_idea_carrier`
- `MING_idea_chemical`
- `MING_idea_circumnavigation`
- `MING_idea_cleansed_bureaucracy`
- `MING_idea_conquer_japan`
- `MING_idea_divine_artillery`
- `MING_idea_divine_blood`
- `MING_idea_divine_flyers`
- `MING_idea_divine_punishment`
- `MING_idea_dollar_diplomacy`
- `MING_idea_dongchang`
- `MING_idea_donglin`
- `MING_idea_dragon_cavalry`
- `MING_idea_eight_legged`
- `MING_idea_enlightened`
- `MING_idea_eternal_engine`
- `MING_idea_eternal_mandate`
- `MING_idea_eunuch_purge`
- `MING_idea_exams`
- `MING_idea_grand_review`
- `MING_idea_grand_secretariat`
- `MING_idea_heavenly_army`
- `MING_idea_heavenly_soldiers`
- `MING_idea_heavenly_workshop`
- `MING_idea_home_front`
- `MING_idea_immortal_guard`
- `MING_idea_jet_program`
- `MING_idea_league_exit`
- `MING_idea_logistics`
- `MING_idea_lunar_calendar`
- `MING_idea_mandate_of_heaven`
- `MING_idea_marines`
- `MING_idea_maritime_empire`
- `MING_idea_moon_airbase`
- `MING_idea_moon_censorate`
- `MING_idea_moon_colony`
- `MING_idea_moon_fleet`
- `MING_idea_move_capital`
- `MING_idea_nine_borders`
- `MING_idea_ocean_of_stars`
- `MING_idea_open_ports`
- `MING_idea_open_seas`
- `MING_idea_pacific`
- `MING_idea_power`
- `MING_idea_princes`
- `MING_idea_psionic_jinyiwei`
- `MING_idea_purple_star`
- `MING_idea_qi_industry`
- `MING_idea_railways`
- `MING_idea_recover_hongkong`
- `MING_idea_retake_north`
- `MING_idea_retake_south`
- `MING_idea_rites`
- `MING_idea_river_fleet`
- `MING_idea_sea_ban`
- `MING_idea_sea_trade`
- `MING_idea_second_expedition`
- `MING_idea_shenjiying`
- `MING_idea_silk_road`
- `MING_idea_sky_armada`
- `MING_idea_sky_fleet`
- `MING_idea_smuggler_purge`
- `MING_idea_southern_route`
- `MING_idea_soviet_pact`
- `MING_idea_special_forces`
- `MING_idea_star_fleet`
- `MING_idea_star_navigation`
- `MING_idea_steel`
- `MING_idea_stellar_empire`
- `MING_idea_strategic_bombing`
- `MING_idea_submarines`
- `MING_idea_suzerain`
- `MING_idea_ten_thousand_nations`
- `MING_idea_terracotta`
- `MING_idea_theocracy`
- `MING_idea_tiangong_yuan`
- `MING_idea_total_war`
- `MING_idea_treasure_fleet`
- `MING_idea_tributary_reform`
- `MING_idea_tribute`
- `MING_idea_united_front`
- `MING_idea_war_empire`
- `MING_idea_war_machine`
- `MING_idea_war_ministry`
- `MING_idea_weishuo`
- `MING_idea_world_tribute`
- `MING_idea_world_war`
- `MING_idea_yellow_sea`
- `MING_idea_yongle_dadian`
- `MING_idea_zongrenfu`
- `MING_last_stand_buff`
- `MING_qm_orthodoxy_idea`
- `MING_state_army`
- `MING_state_balanced`
- `MING_state_budget_air`
- `MING_state_budget_army`
- `MING_state_budget_balanced`
- `MING_state_budget_navy`
- `MING_state_crown`
- `MING_state_debt`
- `MING_state_infl`
- `MING_state_orth_high`
- `MING_state_orth_low`
- `MING_state_orth_max`
- `MING_state_orth_mid`
- `MING_state_scholar`
- `MING_sys_army`
- `MING_sys_austerity`
- `MING_sys_balanced`
- `MING_sys_bonds`
- `MING_sys_budget_air`
- `MING_sys_budget_army`
- `MING_sys_budget_navy`
- `MING_sys_court`
- `MING_sys_crown`
- `MING_sys_inflation`
- `MING_sys_orthodoxy`
- `MING_sys_qm_war`
- `MING_sys_repay`
- `MING_sys_scholar`
- `MING_sys_tax`
- `MING_timed_dragon_vein`
- `MING_timed_dream_purge`
- `MING_timed_qi_boom`
- `MING_volley_buff`
- `MING_voyage_buff`
