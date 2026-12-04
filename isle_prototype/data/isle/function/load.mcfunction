scoreboard objectives add isle_job dummy
scoreboard players add #active isle_job 0
scoreboard players add #running isle_job 0
scoreboard players add #done isle_job 0
scoreboard players add #idx isle_job 0
scoreboard players add #phase isle_job 0
scoreboard players add #total isle_job 0
scoreboard players add #px isle_job 0
scoreboard players add #py isle_job 0
scoreboard players add #pz isle_job 0
execute if score #active isle_job matches 1 unless score #build_version isle_job matches 1 run function isle:incompatible
tellraw @a {"text": "[Остров] Летающий остров 0.18 загружен. Стройка — относительно игрока, дно на +10 выше. Запуск: /function isle:start | телепорт: /function isle:visit", "color": "gold"}
