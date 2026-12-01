function harbor:acquire
scoreboard players set #active harbor_job 1
scoreboard players set #running harbor_job 1
scoreboard players set #idx harbor_job 0
scoreboard players set #clock harbor_job -40
tellraw @a {"text": "[Порт] Начало. Рабочая область X=932..1068, Z=942..1066, Y=92..188 будет ЗАМЕНЕНА.", "color": "gold"}
