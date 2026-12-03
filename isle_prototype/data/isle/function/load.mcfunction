scoreboard objectives add isle_job dummy
scoreboard players add #active isle_job 0
scoreboard players add #running isle_job 0
scoreboard players add #done isle_job 0
scoreboard players add #idx isle_job 0
scoreboard players add #phase isle_job 0
scoreboard players add #total isle_job 0
execute if score #active isle_job matches 1 unless score #build_version isle_job matches 1 run function isle:incompatible
tellraw @a {"text": "[Остров] Летающий остров 0.18 загружен. Сам не строится. Запуск: /function isle:start | телепорт на место: /function isle:visit", "color": "gold"}
