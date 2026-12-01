scoreboard players add #g mmo_timer 1
execute if score #g mmo_run matches 1 if score #g mmo_phase matches 0 if score #g mmo_timer matches 40.. run function mmo:phase_islands
execute if score #g mmo_run matches 1 if score #g mmo_phase matches 1 if score #g mmo_timer matches 40.. run function mmo:phase_build
execute if score #g mmo_run matches 1 if score #g mmo_phase matches 2 if score #g mmo_timer matches 40.. run function mmo:phase_decor
