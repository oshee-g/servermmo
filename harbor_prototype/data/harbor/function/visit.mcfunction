execute if score #done harbor_job matches 1 unless score #active harbor_job matches 1 in minecraft:overworld run tp @s 1006 152 1000
execute unless score #done harbor_job matches 1 run tellraw @s {"text":"[Порт] Сначала дождись завершения стройки. /function harbor:status","color":"yellow"}
