scoreboard players set #active salmon_job 1
scoreboard players set #running salmon_job 0
scoreboard players set #build_version salmon_job 1
scoreboard players set #idx salmon_job 0
scoreboard players set #phase salmon_job 0
scoreboard players set #done salmon_job 0
scoreboard players set #wait salmon_job 0
scoreboard players set #clock salmon_job -40
scoreboard players set #tickets salmon_job 1
scoreboard players set #total salmon_job 1375
function salmon:acquire
execute if score #tickets salmon_job matches 1 run function salmon:armed
execute if score #tickets salmon_job matches 0 run function salmon:failed
