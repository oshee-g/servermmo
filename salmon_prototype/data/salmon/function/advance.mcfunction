scoreboard players set #clock salmon_job 0
function salmon:check_ready
execute if score #ready salmon_job matches 0 run function salmon:wait
execute if score #ready salmon_job matches 1 run scoreboard players set #wait salmon_job 0
execute if score #ready salmon_job matches 1 in minecraft:overworld run function salmon:step
