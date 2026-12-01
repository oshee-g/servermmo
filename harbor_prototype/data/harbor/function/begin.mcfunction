scoreboard players set #active harbor_job 1
scoreboard players set #running harbor_job 0
scoreboard players set #build_version harbor_job 12
scoreboard players set #idx harbor_job 0
scoreboard players set #phase harbor_job 0
scoreboard players set #done harbor_job 0
scoreboard players set #wait harbor_job 0
scoreboard players set #clock harbor_job -40
scoreboard players set #tickets harbor_job 1
scoreboard players set #total harbor_job 534
function harbor:acquire
execute if score #tickets harbor_job matches 1 run function harbor:armed
execute if score #tickets harbor_job matches 0 run function harbor:failed
