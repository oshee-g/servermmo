scoreboard players set #clock harbor_job 0
function harbor:check_ready
execute if score #ready harbor_job matches 0 run function harbor:wait
execute if score #ready harbor_job matches 1 run scoreboard players set #wait harbor_job 0
execute if score #ready harbor_job matches 1 in minecraft:overworld run function harbor:step
