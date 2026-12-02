scoreboard players set #clock isle_job 0
function isle:check_ready
execute if score #ready isle_job matches 0 run function isle:wait
execute if score #ready isle_job matches 1 run scoreboard players set #wait isle_job 0
execute if score #ready isle_job matches 1 in minecraft:overworld run function isle:step
