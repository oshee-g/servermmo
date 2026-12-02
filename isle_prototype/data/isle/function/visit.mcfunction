execute if score #done isle_job matches 1 unless score #active isle_job matches 1 in minecraft:overworld run tp @s 5000 172 5000
execute unless score #done isle_job matches 1 run tellraw @s {"text":"[Остров] Сначала дождись завершения стройки. /function isle:status","color":"yellow"}
