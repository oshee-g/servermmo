package ru.servermmo.players;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerMoveEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerToggleSprintEvent;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;
import ru.servermmo.core.ServerMMOCore;
import ru.servermmo.core.player.PlayerProfile;

/** Расход и восстановление энергии при быстром беге. */
final class EnergyListener implements Listener {

    private static final long REGEN_DELAY_MILLIS = 5_000L;
    private static final long REGEN_INTERVAL_MILLIS = 100L;
    /** Считаем спринт активным, если горизонтальное перемещение было недавно. */
    private static final long ACTIVE_MOVEMENT_WINDOW_MILLIS = 250L;
    private static final long SERVER_TICK_MILLIS = 50L;
    private static final double EXHAUSTED_MAX_HORIZONTAL_BLOCKS_PER_TICK = 0.12D;
    private static final double EXHAUSTED_MOVEMENT_SPEED = 0.05;
    private final JavaPlugin plugin;
    private final Map<UUID, Double> sprintDistance = new ConcurrentHashMap<>();
    private final Map<UUID, Long> lastHorizontalMovementAt = new ConcurrentHashMap<>();
    private final Map<UUID, Long> lastMovementEventAt = new ConcurrentHashMap<>();
    private final Map<UUID, Float> originalWalkSpeed = new ConcurrentHashMap<>();
    private final Map<UUID, Double> originalMovementSpeed = new ConcurrentHashMap<>();
    private final Map<UUID, Long> stoppedAt = new ConcurrentHashMap<>();
    private final Map<UUID, Long> lastRegenAt = new ConcurrentHashMap<>();
    private final BukkitTask regenTask;

    EnergyListener(JavaPlugin plugin) {
        this.plugin = plugin;
        regenTask = Bukkit.getScheduler().runTaskTimer(plugin, this::regenerate, 1L, 1L);
    }

    void stop() {
        regenTask.cancel();
        for (Player player : Bukkit.getOnlinePlayers()) {
            restoreWalkSpeed(player);
            restoreMovementSpeed(player);
        }
        sprintDistance.clear();
        lastHorizontalMovementAt.clear();
        lastMovementEventAt.clear();
        originalWalkSpeed.clear();
        originalMovementSpeed.clear();
        stoppedAt.clear();
        lastRegenAt.clear();
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void limitExhaustedHorizontalMovement(PlayerMoveEvent event) {
        Player player = event.getPlayer();
        UUID uuid = player.getUniqueId();
        long now = System.currentTimeMillis();
        Long previousMoveAt = lastMovementEventAt.put(uuid, now);

        Location from = event.getFrom();
        Location to = event.getTo();
        if (profile(player).energy() > 0L || event instanceof PlayerTeleportEvent
                || to == null || from.getWorld() != to.getWorld()
                || player.isInsideVehicle() || player.isFlying() || player.isGliding()) {
            return;
        }

        double dx = to.getX() - from.getX();
        double dz = to.getZ() - from.getZ();
        double distance = Math.sqrt(dx * dx + dz * dz);
        if (distance <= EXHAUSTED_MAX_HORIZONTAL_BLOCKS_PER_TICK) {
            return;
        }

        long elapsedMillis = previousMoveAt == null
                ? SERVER_TICK_MILLIS : Math.max(0L, now - previousMoveAt);
        double elapsedTicks = elapsedMillis > SERVER_TICK_MILLIS * 3L
                ? 1.0D
                : Math.max(1.0D, elapsedMillis / (double) SERVER_TICK_MILLIS);
        double maxDistance = EXHAUSTED_MAX_HORIZONTAL_BLOCKS_PER_TICK * elapsedTicks;
        if (distance <= maxDistance) {
            return;
        }

        double scale = maxDistance / distance;
        Location limited = to.clone();
        limited.setX(from.getX() + dx * scale);
        limited.setZ(from.getZ() + dz * scale);
        // Preserve the jump's vertical arc while clipping only excess horizontal speed.
        event.setTo(limited);
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void preventSprintWithoutEnergy(PlayerToggleSprintEvent event) {
        if (event.isSprinting() && profile(event.getPlayer()).energy() <= 0L) {
            event.setCancelled(true);
            applyExhaustedMovementSpeed(event.getPlayer());
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onSprint(PlayerToggleSprintEvent event) {
        UUID uuid = event.getPlayer().getUniqueId();
        if (event.isSprinting()) {
            restoreMovementSpeed(event.getPlayer());
            originalWalkSpeed.putIfAbsent(uuid, event.getPlayer().getWalkSpeed());
            applyEnergySpeed(event.getPlayer(), profile(event.getPlayer()));
            stoppedAt.remove(uuid);
            lastRegenAt.remove(uuid);
        } else {
            restoreWalkSpeed(event.getPlayer());
            long now = System.currentTimeMillis();
            stoppedAt.put(uuid, now);
            lastRegenAt.put(uuid, now + REGEN_DELAY_MILLIS);
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onMove(PlayerMoveEvent event) {
        Player player = event.getPlayer();
        if (!player.isSprinting()) {
            return;
        }
        UUID uuid = player.getUniqueId();
        PlayerProfile profile = profile(player);
        if (profile.energy() <= 0L) {
            stopSprintForExhaustion(player);
            return;
        }

        Location from = event.getFrom();
        Location to = event.getTo();
        if (event instanceof PlayerTeleportEvent || to == null
                || from.getWorld() != to.getWorld()) {
            return;
        }
        double dx = to.getX() - from.getX();
        double dz = to.getZ() - from.getZ();
        double distance = Math.sqrt(dx * dx + dz * dz);
        if (distance <= 1.0E-6) {
            return;
        }
        long now = System.currentTimeMillis();
        lastHorizontalMovementAt.put(uuid, now);
        double accumulated = sprintDistance.getOrDefault(uuid, 0.0) + distance;
        long blocks = (long) accumulated;
        sprintDistance.put(uuid, accumulated - blocks);
        if (blocks > 0L) {
            profile.energy(profile.energy() - blocks);
            if (profile.energy() <= 0L) {
                // Exhausted players leave sprint immediately; sprint-start attempts
                // are rejected by preventSprintWithoutEnergy until energy returns.
                stopSprintForExhaustion(player);
                return;
            }
        }
        stoppedAt.remove(uuid);
        lastRegenAt.remove(uuid);
    }

    /** Обновляет скорость после внешнего изменения энергии (например, /energy add). */
    void refreshSprint(Player player) {
        PlayerProfile profile = profile(player);
        if (profile.energy() <= 0L) {
            if (player.isSprinting()) {
                stopSprintForExhaustion(player);
            } else {
                applyExhaustedMovementSpeed(player);
            }
            return;
        }
        restoreMovementSpeed(player);
        if (!player.isSprinting()) {
            return;
        }
        originalWalkSpeed.putIfAbsent(player.getUniqueId(), player.getWalkSpeed());
        applyEnergySpeed(player, profile);
    }

    private boolean movedHorizontallyRecently(Player player, long now) {
        Long lastMove = lastHorizontalMovementAt.get(player.getUniqueId());
        return lastMove != null && now - lastMove <= ACTIVE_MOVEMENT_WINDOW_MILLIS;
    }

    private void applyEnergySpeed(Player player, PlayerProfile profile) {
        Float base = originalWalkSpeed.get(player.getUniqueId());
        if (base == null || profile.maxEnergy() <= 0L) {
            return;
        }
        // Energy is a sprint allowance, not a speed multiplier: preserve the
        // player's normal walk-speed setting while energy remains. Exhaustion
        // applies the separate movement-attribute penalty below.
        player.setWalkSpeed(base);
    }

    private void stopSprintForExhaustion(Player player) {
        UUID uuid = player.getUniqueId();
        sprintDistance.put(uuid, 0.0);
        player.setSprinting(false);
        restoreWalkSpeed(player);
        applyExhaustedMovementSpeed(player);
        long now = System.currentTimeMillis();
        stoppedAt.putIfAbsent(uuid, now);
        lastRegenAt.putIfAbsent(uuid, now + REGEN_DELAY_MILLIS);
    }

    private void restoreWalkSpeed(Player player) {
        Float base = originalWalkSpeed.remove(player.getUniqueId());
        if (base != null) {
            player.setWalkSpeed(base);
        }
    }

    private void applyExhaustedMovementSpeed(Player player) {
        AttributeInstance movementSpeed = player.getAttribute(Attribute.MOVEMENT_SPEED);
        if (movementSpeed == null) {
            return;
        }
        UUID uuid = player.getUniqueId();
        originalMovementSpeed.putIfAbsent(uuid, movementSpeed.getBaseValue());
        if (Double.compare(movementSpeed.getBaseValue(), EXHAUSTED_MOVEMENT_SPEED) != 0) {
            movementSpeed.setBaseValue(EXHAUSTED_MOVEMENT_SPEED);
        }
    }

    private void restoreMovementSpeed(Player player) {
        Double original = originalMovementSpeed.remove(player.getUniqueId());
        if (original == null) {
            return;
        }
        AttributeInstance movementSpeed = player.getAttribute(Attribute.MOVEMENT_SPEED);
        // Do not overwrite a different base value another plugin may have set
        // while this exhaustion penalty was active.
        if (movementSpeed != null
                && Double.compare(movementSpeed.getBaseValue(), EXHAUSTED_MOVEMENT_SPEED) == 0) {
            movementSpeed.setBaseValue(original);
        }
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onJoin(PlayerJoinEvent event) {
        long now = System.currentTimeMillis();
        UUID uuid = event.getPlayer().getUniqueId();
        stoppedAt.put(uuid, now);
        lastRegenAt.put(uuid, now + REGEN_DELAY_MILLIS);
        sprintDistance.put(uuid, 0.0);
        lastHorizontalMovementAt.remove(uuid);
        lastMovementEventAt.remove(uuid);
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onQuit(PlayerQuitEvent event) {
        UUID uuid = event.getPlayer().getUniqueId();
        restoreWalkSpeed(event.getPlayer());
        restoreMovementSpeed(event.getPlayer());
        sprintDistance.remove(uuid);
        lastHorizontalMovementAt.remove(uuid);
        lastMovementEventAt.remove(uuid);
        stoppedAt.remove(uuid);
        lastRegenAt.remove(uuid);
    }

    private void regenerate() {
        long now = System.currentTimeMillis();
        ServerMMOCore core = ServerMMOCore.get();
        if (core == null) {
            return;
        }
        for (Player player : Bukkit.getOnlinePlayers()) {
            UUID uuid = player.getUniqueId();
            PlayerProfile profile = profile(player);
            if (profile.energy() <= 0L) {
                applyExhaustedMovementSpeed(player);
            } else {
                restoreMovementSpeed(player);
            }
            if (player.isSprinting()) {
                if (profile.energy() <= 0L) {
                    // Re-assert the stop every tick in case the client keeps sending
                    // sprint input after the exhaustion event.
                    stopSprintForExhaustion(player);
                    continue;
                }
                if (movedHorizontallyRecently(player, now)) {
                    stoppedAt.remove(uuid);
                    lastRegenAt.remove(uuid);
                    continue;
                }
                // Sprint can remain toggled while stationary; once real horizontal
                // movement stops, treat that as recovery time.
                stoppedAt.putIfAbsent(uuid, now);
                lastRegenAt.putIfAbsent(uuid, now + REGEN_DELAY_MILLIS);
            }
            long stop = stoppedAt.computeIfAbsent(uuid, ignored -> now);
            if (now - stop < REGEN_DELAY_MILLIS) {
                continue;
            }
            long previous = lastRegenAt.computeIfAbsent(uuid,
                    ignored -> stop + REGEN_DELAY_MILLIS);
            if (now < previous + REGEN_INTERVAL_MILLIS) {
                continue;
            }
            long points = (now - previous) / REGEN_INTERVAL_MILLIS;
            lastRegenAt.put(uuid, previous + points * REGEN_INTERVAL_MILLIS);
            profile.energy(profile.energy() + points);
            if (profile.energy() > 0L) {
                restoreMovementSpeed(player);
            }
        }
    }

    private static PlayerProfile profile(Player player) {
        return ServerMMOCore.get().players().getOrCreate(player);
    }
}
