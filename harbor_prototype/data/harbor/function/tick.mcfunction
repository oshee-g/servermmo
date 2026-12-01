execute if score #active harbor_job matches 1 if score #build_version harbor_job matches 15 if score #running harbor_job matches 1 run scoreboard players add #clock harbor_job 1
execute if score #active harbor_job matches 1 if score #build_version harbor_job matches 15 if score #running harbor_job matches 1 if score #clock harbor_job matches 4.. run function harbor:advance
