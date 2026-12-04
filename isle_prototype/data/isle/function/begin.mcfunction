scoreboard players set #active isle_job 1
scoreboard players set #running isle_job 0
scoreboard players set #build_version isle_job 1
scoreboard players set #idx isle_job 0
scoreboard players set #phase isle_job 0
scoreboard players set #done isle_job 0
scoreboard players set #wait isle_job 0
scoreboard players set #clock isle_job -40
scoreboard players set #tickets isle_job 1
execute as @p at @p store position x score isle_job #px
execute as @p at @p store position y score isle_job #py
execute as @p at @p store position z score isle_job #pz
scoreboard players set #total isle_job 3188
function isle:acquire
execute if score #tickets isle_job matches 1 run function isle:armed
execute if score #tickets isle_job matches 0 run function isle:failed
