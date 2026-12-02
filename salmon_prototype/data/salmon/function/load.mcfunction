scoreboard objectives add salmon_job dummy
scoreboard players add #active salmon_job 0
scoreboard players add #running salmon_job 0
scoreboard players add #done salmon_job 0
scoreboard players add #idx salmon_job 0
scoreboard players add #phase salmon_job 0
scoreboard players add #total salmon_job 0
execute if score #active salmon_job matches 1 unless score #build_version salmon_job matches 1 run function salmon:incompatible
tellraw @a {"text": "[Река] Река 0.1 загружена. Сам не строится. /function salmon:start", "color": "gold"}
