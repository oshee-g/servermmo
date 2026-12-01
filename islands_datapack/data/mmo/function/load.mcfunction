scoreboard objectives add mmo_timer dummy
scoreboard objectives add mmo_phase dummy
scoreboard objectives add mmo_idx dummy
scoreboard objectives add mmo_run dummy
scoreboard players set #g mmo_timer 0
scoreboard players set #g mmo_phase 0
scoreboard players set #g mmo_idx 0
scoreboard players set #g mmo_run 1
function mmo:welcome
