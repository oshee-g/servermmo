execute unless score #active harbor_job matches 1 run function harbor:begin
execute if score #active harbor_job matches 1 if score #running harbor_job matches 0 run function harbor:resume
