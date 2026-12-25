package ru.servermmo.players;

import java.util.Map;
import java.util.Set;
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
    private static final double EXHAUSTED_AIR_DRAG_VALUE = 3.0D;
    private final JavaPlugin plugin;
    private final Map<UUID, Double> sprintDistance = new ConcurrentHashMap<>();
    private final Map<UUID, Long> lastHorizontalMovementAt = new ConcurrentHashMap<>();
    private final Map<UUID, Float> originalWalkSpeed = new ConcurrentHashMap<>();
    private final Map<UUID, Double> originalAirDragModifier = new ConcurrentHashMap<>();
    private final Set<UUID> sprintRequested = ConcurrentHashMap.newKeySet();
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
            restoreAirDragModifier(player);
        }
        sprintDistance.clear();
        lastHorizontalMovementAt.clear();
        originalWalkSpeed.clear();
        originalAirDragModifier.clear();
        sprintRequested.clear();
        stoppedAt.clear();
        lastRegenAt.clear();
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void preventSprintWithoutEnergy(PlayerToggleSprintEvent event) {
        Player player = event.getPlayer();
        UUID uuid = player.getUniqueId();
        if (!event.isSprinting()) {
            sprintRequested.remove(uuid);
            return;
        }

        sprintRequested.add(uuid);
        if (profile(player).energy() <= 0L) {
            event.setCancelled(true);
            player.setSprinting(false);
            applyExhaustedAirDrag(player);
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onSprint(PlayerToggleSprintEvent event) {
        UUID uuid = event.getPlayer().getUniqueId();
        if (event.isSprinting()) {
            restoreAirDragModifier(event.getPlayer());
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
        UUID uuid = player.getUniqueId();
        boolean wantsSprint = player.isSprinting() || sprintRequested.contains(uuid);
        if (!wantsSprint) {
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
        PlayerProfile profile = profile(player);
        if (profile.energy() <= 0L) {
            if (player.isSprinting()) {
                stopSprintForExhaustion(player);
            } else {
                applyExhaustedAirDrag(player);
            }
            stoppedAt.remove(uuid);
            lastRegenAt.remove(uuid);
            return;
        }

        if (!player.isSprinting()) {
            originalWalkSpeed.putIfAbsent(uuid, player.getWalkSpeed());
            applyEnergySpeed(player, profile);
            player.setSprinting(true);
        }
        double accumulated = sprintDistance.getOrDefault(uuid, 0.0) + distance;
        long blocks = (long) accumulated;
        sprintDistance.put(uuid, accumulated - blocks);
        if (blocks > 0L) {
            profile.energy(profile.energy() - blocks);
            if (profile.energy() <= 0L) {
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
                applyExhaustedAirDrag(player);
            }
            return;
        }
        restoreAirDragModifier(player);
        resumeRequestedSprint(player, profile);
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
        // player's normal walk-speed setting at all energy levels.
        player.setWalkSpeed(base);
    }

    private void resumeRequestedSprint(Player player, PlayerProfile profile) {
        UUID uuid = player.getUniqueId();
        if (profile.energy() <= 0L || player.isSprinting() || !sprintRequested.contains(uuid)) {
            return;
        }
        originalWalkSpeed.putIfAbsent(uuid, player.getWalkSpeed());
        applyEnergySpeed(player, profile);
        player.setSprinting(true);
        stoppedAt.remove(uuid);
        lastRegenAt.remove(uuid);
    }

    private void stopSprintForExhaustion(Player player) {
        UUID uuid = player.getUniqueId();
        sprintDistance.put(uuid, 0.0);
        player.setSprinting(false);
        restoreWalkSpeed(player);
        applyExhaustedAirDrag(player);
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

    private void applyExhaustedAirDrag(Player player) {
        AttributeInstance airDrag = player.getAttribute(Attribute.AIR_DRAG_MODIFIER);
        if (airDrag == null) {
            return;
        }
        UUID uuid = player.getUniqueId();
        originalAirDragModifier.putIfAbsent(uuid, airDrag.getBaseValue());
        double exhausted = EXHAUSTED_AIR_DRAG_VALUE;
        if (Double.compare(airDrag.getBaseValue(), exhausted) != 0) {
            airDrag.setBaseValue(exhausted);
        }
    }

    private void restoreAirDragModifier(Player player) {
        Double original = originalAirDragModifier.remove(player.getUniqueId());
        if (original == null) {
            return;
        }
        AttributeInstance airDrag = player.getAttribute(Attribute.AIR_DRAG_MODIFIER);
        double exhausted = EXHAUSTED_AIR_DRAG_VALUE;
        if (airDrag != null && Double.compare(airDrag.getBaseValue(), exhausted) == 0) {
            airDrag.setBaseValue(original);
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
        sprintRequested.remove(uuid);
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onQuit(PlayerQuitEvent event) {
        UUID uuid = event.getPlayer().getUniqueId();
        restoreWalkSpeed(event.getPlayer());
        restoreAirDragModifier(event.getPlayer());
        sprintDistance.remove(uuid);
        lastHorizontalMovementAt.remove(uuid);
        sprintRequested.remove(uuid);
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
                applyExhaustedAirDrag(player);
            } else {
                restoreAirDragModifier(player);
            }
            boolean wantsSprint = player.isSprinting() || sprintRequested.contains(uuid);
            if (wantsSprint) {
                if (profile.energy() <= 0L && player.isSprinting()) {
                    // Keep sprint disabled, but remember the held sprint input so
                    // movement cannot be mistaken for rest while exhausted.
                    stopSprintForExhaustion(player);
                } else if (profile.energy() > 0L) {
                    resumeRequestedSprint(player, profile);
                }
                if (movedHorizontallyRecently(player, now)) {
                    stoppedAt.remove(uuid);
                    lastRegenAt.remove(uuid);
                    continue;
                }
                // Sprint input may remain held while stationary; recovery starts
                // only after the horizontal movement has actually stopped.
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
        }
    }

    private static PlayerProfile profile(Player player) {
        return ServerMMOCore.get().players().getOrCreate(player);
    }
}
