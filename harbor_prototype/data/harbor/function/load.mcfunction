scoreboard objectives add harbor_job dummy
scoreboard players add #active harbor_job 0
scoreboard players add #running harbor_job 0
scoreboard players add #done harbor_job 0
scoreboard players add #idx harbor_job 0
scoreboard players add #phase harbor_job 0
scoreboard players add #total harbor_job 0
execute if score #active harbor_job matches 1 unless score #build_version harbor_job matches 10 run function harbor:incompatible
tellraw @a {"text": "[Порт] Порт 0.10 загружен. Сам не строится. /function harbor:start", "color": "gold"}
