package ru.servermmo.hud;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.Style;

/**
 * Раскладка панели HUD из глифов ресурспака.
 *
 * <p>Клиент рисует панель строками босс-бара и сам центрует каждую строку.
 * Поэтому строки дополняются пробелами до ширины подложки: центр остаётся
 * общим, а текст можно начать с отдельной координаты под эмблемой каждого
 * класса.</p>
 *
 * <p>Отсюда же и вся арифметика отступов (подробно в {@link HudLayout}):
 * сдвиг двигает строку на <b>половину</b> своей величины, а ширина
 * интерфейса, от которой считается центр, зависит от разрешения окна и
 * масштаба GUI. Поэтому готовый сдвиг в конфиг не кладём — его считает
 * {@link HudLayout} по масштабу интерфейса игрока.</p>
 *
 * <p>Панель класса - подложка под все три строки: она живёт в первой
 * строке, а текст следующих двух ложится поверх неё (шаг между строками
 * босс-бара у клиента 10 + lineHeight = 19 px). Панель 256x96: ширину больше
 * нельзя (предел атласа шрифта клиента 256x256), поэтому она выше, а не
 * шире.</p>
 *
 * <p>Весь текст панели — свои глифы шрифта servermmo:hud (атлас hud_text.png:
 * кириллица, латиница, цифры, знаки), поэтому текст можно двигать отдельно
 * от значков (команда /hud texty). Ширины глифов берутся из
 * font-metrics.properties, как у значков.</p>
 */
final class HudText {

    /** Глифы шрифта ресурспака. */
    private static final Style GLYPHS = Style.style()
            .font(Key.key("servermmo", "hud"))
            .color(NamedTextColor.WHITE)
            .build();
    /** Панели классов: по одному глифу на класс в каждом варианте offsety. */
    private static final int PANEL_CLASS_COUNT = HudProfile.CLASSES.length;
    /** Диапазоны точных смещений команд, в пикселях интерфейса. */
    static final int PANEL_OFFSET_RANGE = 100;
    static final int ICON_OFFSET_RANGE = 100;
    static final int TEXT_X_OFFSET_RANGE = 100;
    private static final int VARIANT_COUNT = 2 * ICON_OFFSET_RANGE + 1;
    private static final int PUA_START = 0xF0000;
    private static final int PUA_FIRST_PLANE_COUNT = 0xFFFFE - PUA_START;
    /**
     * Текст панели своими глифами (атлас hud_text.png): кириллица, латиница,
     * цифры и знаки. Текст и мелкие значки/цифры используют варианты высоты
     * для команды texty; большая эмблема панели остаётся на месте.
     */
    private static final String TEXT_CHARS =
            "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
            + "абвгдежзийклмнопрстуфхцчшщъыьэюя"
            + "Ёё"
            + "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            + "abcdefghijklmnopqrstuvwxyz"
            + "0123456789"
            + "_/-·.,!?:;()[]{}+=*#@%&|<>"
            + "—–«»№°±×÷§`'\"\\~^$";
    /** Inline-варианты: цифры, валюты и уровни; добавочные BMP-PUA для суффиксов и щита. */
    private static final String INLINE_DIGIT_CHARS = "0123456789/ ";
    private static final String INLINE_DIGIT_SUFFIX_CHARS = "кмBT,-";
    private static final int INLINE_MONEY_OFFSET = INLINE_DIGIT_CHARS.length();
    private static final int INLINE_LEVEL_OFFSET = INLINE_MONEY_OFFSET + 6;
    private static final int INLINE_CLAN_OFFSET = INLINE_LEVEL_OFFSET + 100;
    private static final int INLINE_GLYPH_COUNT = INLINE_CLAN_OFFSET + 100;
    /** BMP-PUA extension after the timer-digit range; avoids exhausting supplementary HUD codes. */
    private static final int INLINE_AUX_BASE = 0xF1DA;
    private static final int INLINE_AUX_VARIANT_GLYPH_COUNT =
            INLINE_DIGIT_SUFFIX_CHARS.length() + 1;
    private static final int INLINE_AUX_CLAN_EMPTY_INDEX = INLINE_DIGIT_SUFFIX_CHARS.length();
    private static final int INLINE_START_INDEX = 0;
    private static final int INLINE_VARIANT_TOTAL = VARIANT_COUNT * INLINE_GLYPH_COUNT;
    private static final int PANEL_START_INDEX = INLINE_VARIANT_TOTAL;
    private static final int PANEL_VARIANT_TOTAL = VARIANT_COUNT * PANEL_CLASS_COUNT;
    private static final int TEXT_START_INDEX = PANEL_START_INDEX + PANEL_VARIANT_TOTAL;
    private static final int TEXT_VARIANT_TOTAL = VARIANT_COUNT * TEXT_CHARS.length();
    private static final int TEXT_SMALL_START_INDEX = TEXT_START_INDEX + TEXT_VARIANT_TOTAL;
    /** Ромбы уровней игрока 1..100 (номер нарисован на ромбе, без «lvl»). */
    private static final int LEVEL_BASE = 0xE400;
    /** Щиты уровней клана 1..100 (номер нарисован на щите, без «lvl»). */
    private static final int CLAN_BASE = 0xE470;
    private static final int CLAN_EMPTY_GLYPH = 0xE4D4;
    /** Снаряжение: сердце, меч, топор, посох, молот, коса, вилы, лук, копьё, щит. */
    private static final char GEAR_HEART = '\uE300';
    private static final char GEAR_SWORD = '\uE301';
    private static final char GEAR_SHIELD = '\uE309';
    /** BMP PUA-база с вариантами высоты для сгенерированного значка энергии. */
    private static final int HOTBAR_ENERGY_BASE = 0xE800;
    /** Full-width status glyphs: 1-pixel fill resolution, no stitched tiles. */
    private static final int STATUS_BAR_WIDTH = 120;
    private static final int STATUS_BAR_FILL_PIXELS = STATUS_BAR_WIDTH - 2;
    private static final int STATUS_BAR_STATE_COUNT = STATUS_BAR_FILL_PIXELS + 1;
    private static final int STATUS_ICON_COLUMN_WIDTH = 21;
    private static final int STATUS_ICON_GAP = 4;
    private static final int STATUS_GROUP_GAP = 4;
    private static final String STATUS_TEXT_CHARS = "0123456789/ кмBT,-";
    private static final int STATUS_HEALTH_ICON_INDEX = 0;
    private static final int STATUS_ENERGY_ICON_INDEX = 1;
    private static final int STATUS_HEALTH_BAR_START_INDEX = 2;
    private static final int STATUS_ENERGY_BAR_START_INDEX =
            STATUS_HEALTH_BAR_START_INDEX + STATUS_BAR_STATE_COUNT;
    private static final int STATUS_HEALTH_TEXT_START_INDEX =
            STATUS_ENERGY_BAR_START_INDEX + STATUS_BAR_STATE_COUNT;
    private static final int STATUS_ENERGY_TEXT_START_INDEX =
            STATUS_HEALTH_TEXT_START_INDEX + STATUS_TEXT_CHARS.length();
    /** Валюты и значки панели: монеты, коины, нанагемы, клан, свиток, боевые очки. */
    private static final char MONEY_COINS = '\uE310';
    private static final char MONEY_STAR = '\uE311';
    private static final char MONEY_GEM = '\uE312';
    private static final char MONEY_CLAN = '\uE313';
    /** Свиток перед ником в первой строке панели. */
    private static final char MONEY_SCROLL = '\uE314';
    /** Боевые очки: серебряная монета с двумя мечами. */
    private static final char MONEY_BATTLE = '\uE315';
    /** Квадратные иконки справа: до 8 шт. */
    private static final int ABILITY_BASE = 0xE320;

    /**
     * Полоса текста новых панелей: эмблема занимает левую часть, строки HUD
     * идут справа от неё. Координаты проверены на панели 256x96.
     */
    /** Базовая текстовая область в системе координат панели Воина. */
    private static final int CONTENT_LEFT = 84;
    private static final int CONTENT_RIGHT = 239;
    /**
     * Поправка начала строк от эмблемы до чистой полосы каждой панели.
     * Индексы совпадают с HudProfile.CLASSES; Воин — нулевая точка.
     */
    private static final int[] CLASS_TEXT_X_ADJUST = {
            0, 0, 0, 10, 4, 4
    };
    /** Вертикальная подгонка трёх строк по центрам полос относительно Воина. */
    private static final int[][] CLASS_ROW_TEXT_Y_ADJUST = {
            {0, 0, 0},       // воин — эталон
            {12, 11, 10},    // лучник
            {9, 7, 6},       // маг
            {4, 4, 3},       // паладин
            {3, 3, 2},       // вампир
            {8, 10, 12}      // некромант
    };
    /** Зазор между значком и числом, px. */
    private static final int ICON_GAP = 1;
    /** Зазор между колонками строки, px. */
    private static final int COLUMN_GAP = 3;
    /** Более плотные интервалы валютной строки, чтобы четыре значения помещались. */
    private static final int MONEY_ICON_GAP = 1;
    private static final int MONEY_COLUMN_GAP = 0;

    /** Сердце (здоровье) и меч (урон) - старые 8-пиксельные глифы. */
    static final char HEART = '\uE010';
    static final char SWORD = '\uE011';

    private static final char BLANK_6 = '\uE10A';
    private static final char BLANK_4 = '\uE101';
    private static final char BLANK_2 = '\uE100';
    private static final char BLANK_1 = '\uE110';

    /** Ступеней затухания индикатора урона (0 - полная яркость). */
    static final int FADE_STEPS = 5;
    /** supplementary-PUA layout synchronized with tools/gen_resourcepack.py. */
    private static final int HOTBAR_LEFT_GEAR_COUNT = 3;
    private static final int HOTBAR_LEFT_DIGIT_COUNT = 10;
    private static final int HOTBAR_LEFT_GEAR_OFFSET = 0;
    private static final int HOTBAR_LEFT_DIGIT_OFFSET = HOTBAR_LEFT_GEAR_COUNT;
    private static final int HOTBAR_LEFT_FADE_OFFSET =
            HOTBAR_LEFT_GEAR_COUNT + HOTBAR_LEFT_DIGIT_COUNT;
    private static final int HOTBAR_LEFT_VARIANT_GLYPH_COUNT =
            HOTBAR_LEFT_FADE_OFFSET + FADE_STEPS * 12;
    /** Dynamic inline digits need +13px texty to share the dropped hotbar digit baseline. */
    private static final int HOTBAR_TEXT_BASELINE_OFFSET = 13;
    private static final int HOTBAR_LEFT_START_INDEX =
            TEXT_SMALL_START_INDEX + TEXT_VARIANT_TOTAL;
    private static final int HOTBAR_LEFT_VARIANT_TOTAL =
            VARIANT_COUNT * HOTBAR_LEFT_VARIANT_GLYPH_COUNT;
    private static final int HOTBAR_RIGHT_START_INDEX =
            HOTBAR_LEFT_START_INDEX + HOTBAR_LEFT_VARIANT_TOTAL;
    private static final int HOTBAR_RIGHT_VARIANT_GLYPH_COUNT = 8;
    private static final int HOTBAR_CENTER_START_INDEX = HOTBAR_RIGHT_START_INDEX
            + VARIANT_COUNT * HOTBAR_RIGHT_VARIANT_GLYPH_COUNT;
    private static final int STATUS_OFFSET_START_INDEX = HOTBAR_CENTER_START_INDEX + VARIANT_COUNT;
    private static final int STATUS_Y_OFFSET_RANGE = ICON_OFFSET_RANGE;
    private static final int STATUS_Y_VARIANT_STRIDE =
            2 + 2 * STATUS_BAR_STATE_COUNT + 2 * STATUS_TEXT_CHARS.length();
    private static final int STATUS_Y_VARIANT_START_INDEX = STATUS_OFFSET_START_INDEX
            + 2 + 2 * STATUS_BAR_STATE_COUNT + 2 * STATUS_TEXT_CHARS.length();
    /** BMP PUA-база затемнённых вариантов центральной иконки (201 offsets). */
    private static final int HOTBAR_CENTER_DARK_BASE = 0xE900;
    private static final int HOTBAR_CENTER_DIGIT_COUNT = 10;
    private static final int HOTBAR_CENTER_DIGIT_BASE = 0xEA00;
    /** База кодовых точек ступеней: ступень L - FADE_BASE + L*16 + позиция. */
    private static final int FADE_BASE = 0xE200;
    /**
     * Цифры хотбара: те же PNG, что и цифры панели, но отдельные кодовые
     * точки и ниже (ascent -1 в шрифте) — чтобы цифры строки экшн-бара стояли
     * по центру опущенных значков, а не выше них. Панель цифры не трогаем.
     * Порядок тот же, что в DIGIT_CHARS генератора: 0-9, /, пробел.
     */
    private static final int HOTBAR_DIGIT_BASE = 0xE600;
    /** База ступеней затухания для хотбара: ступень L - E610 + L*16 + позиция. */
    private static final int HOTBAR_FADE_BASE = 0xE610;

    private static final char SHIFT_RIGHT = '\uE110';
    private static final char SHIFT_LEFT = '\uE120';

    /**
     * Старший бит сдвига: глифы \uE110+i и \uE120+i дают +2^i и -2^i.
     *
     * <p>Бит 11 — это ±2048, то есть любой сдвиг до ±4095 px. Раньше хватало
     * 9 бита (±1023), но этого не достаёт до левого края на масштабе 1 и на
     * широком экране: интерфейс там бывает шире 2048 px.</p>
     */
    private static final int SHIFT_BITS = 11;

    private final Map<Integer, Integer> advances;

    HudText(InputStream metrics) {
        this.advances = load(metrics);
    }

    private static Map<Integer, Integer> load(InputStream stream) {
        Map<Integer, Integer> map = new HashMap<>();
        // запасные значения: цифры 7 px, «1» 6 px, значки 32 px, панель 240 px
        for (char digit = '0'; digit <= '9'; digit++) {
            map.put((int) digit, 7);
        }
        map.put((int) '1', 6);
        map.put((int) '/', 7);
        map.put((int) ' ', 4);
        for (int i = 0; i < 12; i++) {
            map.put((int) (HOTBAR_DIGIT_BASE + i), i == 1 ? 6 : 7);
        }
        for (int step = 0; step < FADE_STEPS; step++) {
            int base = HOTBAR_FADE_BASE + step * 16;
            for (int digit = 0; digit <= 9; digit++) {
                map.put((int) (base + digit), digit == 1 ? 6 : 7);
            }
            map.put((int) (base + 10), 7);
            map.put((int) (base + 11), 8);
        }
        for (char letter : "LVXP".toCharArray()) {
            map.put((int) letter, 7);
        }
        map.put((int) HEART, 8);
        map.put((int) SWORD, 8);
        for (int i = 0; i < 10; i++) {
            map.put((int) (0xE300 + i), 20);
        }
        for (int i = 0; i < 6; i++) {
            map.put((int) (0xE310 + i), 14);
        }
        for (int i = 0; i < 8; i++) {
            map.put((int) (ABILITY_BASE + i), 20);
        }
        for (int variant = 0; variant < VARIANT_COUNT; variant++) {
            map.put(puaCodePoint(HOTBAR_CENTER_START_INDEX + variant), 33);
            map.put(HOTBAR_CENTER_DARK_BASE + variant, 33);
            int digitStart = HOTBAR_CENTER_DIGIT_BASE
                    + variant * HOTBAR_CENTER_DIGIT_COUNT;
            for (int digit = 0; digit < HOTBAR_CENTER_DIGIT_COUNT; digit++) {
                map.put(digitStart + digit, digit == 1 ? 6 : 7);
            }
        }
        for (int i = 0; i < 100; i++) {
            map.put((int) (LEVEL_BASE + i), 14);
        }
        for (int i = 0; i < 100; i++) {
            map.put((int) (CLAN_BASE + i), 14);
        }
        for (int variant = 0; variant < VARIANT_COUNT; variant++) {
            int inlineStart = INLINE_START_INDEX + variant * INLINE_GLYPH_COUNT;
            for (int i = 0; i < INLINE_GLYPH_COUNT; i++) {
                int advance = i < INLINE_MONEY_OFFSET ? 7 : 14;
                map.put(puaCodePoint(inlineStart + i), advance);
            }
            int panelStart = PANEL_START_INDEX + variant * PANEL_CLASS_COUNT;
            for (int i = 0; i < PANEL_CLASS_COUNT; i++) {
                map.put(puaCodePoint(panelStart + i), 256);
            }
            int textStart = TEXT_START_INDEX + variant * TEXT_CHARS.length();
            int smallStart = TEXT_SMALL_START_INDEX + variant * TEXT_CHARS.length();
            for (int i = 0; i < TEXT_CHARS.length(); i++) {
                map.put(puaCodePoint(textStart + i), 16);
                map.put(puaCodePoint(smallStart + i), 8);
            }
            int auxStart = INLINE_AUX_BASE + variant * INLINE_AUX_VARIANT_GLYPH_COUNT;
            for (int i = 0; i < INLINE_AUX_VARIANT_GLYPH_COUNT; i++) {
                map.put(auxStart + i, i == INLINE_AUX_CLAN_EMPTY_INDEX ? 14 : 7);
            }
            int hotbarLeftStart = HOTBAR_LEFT_START_INDEX
                    + variant * HOTBAR_LEFT_VARIANT_GLYPH_COUNT;
            for (int i = 0; i < HOTBAR_LEFT_GEAR_COUNT; i++) {
                int advance = switch (i) {
                    case 0 -> 18;
                    case 1 -> 16;
                    default -> 17;
                };
                map.put(puaCodePoint(hotbarLeftStart + HOTBAR_LEFT_GEAR_OFFSET + i), advance);
            }
            for (int i = 0; i < HOTBAR_LEFT_DIGIT_COUNT; i++) {
                map.put(puaCodePoint(hotbarLeftStart + HOTBAR_LEFT_DIGIT_OFFSET + i),
                        i == 1 ? 6 : 7);
            }
            map.put(HOTBAR_ENERGY_BASE + variant, 20);
            for (int step = 0; step < FADE_STEPS; step++) {
                int fadeStart = hotbarLeftStart + HOTBAR_LEFT_FADE_OFFSET + step * 12;
                for (int digit = 0; digit <= 9; digit++) {
                    map.put(puaCodePoint(fadeStart + digit), digit == 1 ? 6 : 7);
                }
                map.put(puaCodePoint(fadeStart + 10), 7);
                map.put(puaCodePoint(fadeStart + 11), 8);
            }
            int hotbarRightStart = HOTBAR_RIGHT_START_INDEX
                    + variant * HOTBAR_RIGHT_VARIANT_GLYPH_COUNT;
            for (int i = 0; i < HOTBAR_RIGHT_VARIANT_GLYPH_COUNT; i++) {
                map.put(puaCodePoint(hotbarRightStart + i), 20);
            }
        }
        for (int step = 0; step < FADE_STEPS; step++) {
            int base = FADE_BASE + step * 16;
            for (int digit = 0; digit <= 9; digit++) {
                map.put((int) (base + digit), digit == 1 ? 6 : 7);
            }
            map.put((int) (base + 10), 7);
            map.put((int) (base + 11), 8);
        }
        if (stream == null) {
            return map;
        }
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(stream, StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (!line.startsWith("advances=")) {
                    continue;
                }
                for (String pair : line.substring("advances=".length()).split(",")) {
                    int colon = pair.indexOf(':');
                    if (colon <= 0) {
                        continue;
                    }
                    try {
                        int codePoint = Integer.parseInt(pair.substring(0, colon).trim(), 16);
                        map.put(codePoint, Integer.parseInt(pair.substring(colon + 1).trim()));
                    } catch (NumberFormatException ignored) {
                        // битая строка - останется запасное значение
                    }
                }
            }
        } catch (IOException ignored) {
            // не смогли прочитать - работаем по запасной таблице
        }
        return map;
    }

    int width(char ch) {
        return width((int) ch);
    }

    private int width(int codePoint) {
        // The extended private HUD glyphs use CJK Extension B codepoints to
        // avoid exhausting Unicode's private-use blocks. Their advances match
        // the original status glyphs exactly.
        int extensionStart = 0x20000 + STATUS_Y_VARIANT_START_INDEX
                - 2 * PUA_FIRST_PLANE_COUNT;
        int extensionEnd = extensionStart
                + STATUS_Y_VARIANT_STRIDE * (2 * STATUS_Y_OFFSET_RANGE + 1);
        int statusGlyphIndex = -1;
        if (codePoint >= extensionStart && codePoint < extensionEnd) {
            statusGlyphIndex = codePoint - extensionStart + 2 * PUA_FIRST_PLANE_COUNT;
        } else if (codePoint >= 0x100000 && codePoint <= 0x10FFFD) {
            statusGlyphIndex = codePoint - 0x100000 + PUA_FIRST_PLANE_COUNT;
        }
        if (statusGlyphIndex >= STATUS_Y_VARIANT_START_INDEX
                && statusGlyphIndex < STATUS_Y_VARIANT_START_INDEX
                        + STATUS_Y_VARIANT_STRIDE * (2 * STATUS_Y_OFFSET_RANGE + 1)) {
            int position = (statusGlyphIndex - STATUS_Y_VARIANT_START_INDEX)
                    % STATUS_Y_VARIANT_STRIDE;
            if (position < 2) {
                return 20;
            }
            if (position < 2 + 2 * STATUS_BAR_STATE_COUNT) {
                return STATUS_BAR_WIDTH;
            }
            position -= 2 + 2 * STATUS_BAR_STATE_COUNT;
            int textIndex = position < STATUS_TEXT_CHARS.length()
                    ? position : position - STATUS_TEXT_CHARS.length();
            int start = position < STATUS_TEXT_CHARS.length()
                    ? STATUS_HEALTH_TEXT_START_INDEX : STATUS_ENERGY_TEXT_START_INDEX;
            return advances.getOrDefault(puaCodePoint(start + textIndex), 7);
        }
        return advances.getOrDefault(codePoint, 7);
    }

    int width(String text) {
        int total = 0;
        for (int i = 0; i < text.length();) {
            int codePoint = text.codePointAt(i);
            total += width(codePoint);
            i += Character.charCount(codePoint);
        }
        return total;
    }

    /** Ширина строки шрифта панели: пробел 4, остальные — по метрикам атласа. */
    int textWidth(String text, int texty) {
        return textWidth(text, texty, false);
    }

    private int textWidth(String text, int texty, boolean small) {
        int total = 0;
        for (int i = 0; i < text.length(); i++) {
            char ch = text.charAt(i);
            total += ch == ' ' ? 4 : width(textGlyph(ch, texty, small));
        }
        return total;
    }

    /**
     * Ник первой строки: при достижении 11 символов переходит на компактный
     * шрифт; если даже в нём строка не помещается, аккуратно обрезается.
     */
    private int titleBudget(String levelNumber, String xpFraction, boolean small,
                            int contentLeft, int contentRight, int textx, int texty) {
        int iconGap = small ? 1 : ICON_GAP;
        int columnGap = small ? 2 : COLUMN_GAP;
        return (contentRight - contentLeft - textx) - width(MONEY_SCROLL) - iconGap
                - width(levelNumber) - columnGap
                - width(inlineText(xpFraction, texty)) - columnGap;
    }

    private String fitTitle(String playerName, String levelNumber, String xpFraction,
                            int texty, boolean small, int contentLeft, int contentRight,
                            int textx) {
        int budget = titleBudget(levelNumber, xpFraction, small, contentLeft,
                contentRight, textx, texty);
        String name = playerName == null ? "" : playerName;
        while (textWidth(name, texty, small) > budget && !name.isEmpty()) {
            name = name.substring(0, name.length() - 1);
        }
        return name;
    }

    /** Ширина глифа-панели класса: по ней считается сдвиг всей панели. */
    int panelWidth(int classIndex) {
        int index = Math.max(0, Math.min(PANEL_CLASS_COUNT - 1, classIndex));
        return width(puaCodePoint(PANEL_START_INDEX + variantIndex(0) * PANEL_CLASS_COUNT + index));
    }

    /** Глиф текста с учётом сдвига (texty) и размера шрифта. */
    private String playerLevelGlyphs(String level, int texty) {
        return toGlyphs(level + "lvl", texty, true);
    }

    private int textGlyph(char ch, int texty) {
        return textGlyph(ch, texty, false);
    }

    private int textGlyph(char ch, int texty, boolean small) {
        int index = TEXT_CHARS.indexOf(ch);
        if (index < 0) {
            index = TEXT_CHARS.indexOf('?');
        }
        int start = small ? TEXT_SMALL_START_INDEX : TEXT_START_INDEX;
        return puaCodePoint(start + variantIndex(texty) * TEXT_CHARS.length() + index);
    }

    /** Строка текста в глифы шрифта панели (пробел — space-провайдер). */
    private String toGlyphs(String text, int texty) {
        return toGlyphs(text, texty, false);
    }

    private String toGlyphs(String text, int texty, boolean small) {
        StringBuilder sb = new StringBuilder(text.length());
        for (int i = 0; i < text.length(); i++) {
            char ch = text.charAt(i);
            // Обычный пробел некоторые версии клиента рисуют без advance в
            // bitmap-шрифте; явный space-глиф гарантирует видимый интервал.
            if (ch == ' ') {
                sb.append(BLANK_4);
            } else {
                sb.appendCodePoint(textGlyph(ch, texty, small));
            }
        }
        return sb.toString();
    }

    private static int variantIndex(int offset) {
        return Math.max(-ICON_OFFSET_RANGE, Math.min(ICON_OFFSET_RANGE, offset))
                + ICON_OFFSET_RANGE;
    }

    private static int statusVariantIndex(int offset) {
        return Math.max(-STATUS_Y_OFFSET_RANGE,
                Math.min(STATUS_Y_OFFSET_RANGE, offset)) + STATUS_Y_OFFSET_RANGE;
    }

    private static int puaCodePoint(int index) {
        if (index < PUA_FIRST_PLANE_COUNT) {
            return PUA_START + index;
        }
        if (index < 2 * PUA_FIRST_PLANE_COUNT) {
            return 0x100000 + index - PUA_FIRST_PLANE_COUNT;
        }
        return 0x20000 + index - 2 * PUA_FIRST_PLANE_COUNT;
    }

    private static String glyphString(int codePoint) {
        return new String(Character.toChars(codePoint));
    }

    /** Подбирает вертикальный вариант цифры/малого значка под /hud texty. */
    private static int inlineGlyph(int codePoint, int texty) {
        int offset;
        int index;
        int digitIndex = INLINE_DIGIT_CHARS.indexOf(codePoint);
        if (digitIndex >= 0) {
            offset = 0;
            index = digitIndex;
        } else if (codePoint >= 0xE310 && codePoint < 0xE316) {
            offset = INLINE_MONEY_OFFSET;
            index = codePoint - 0xE310;
        } else if (codePoint >= LEVEL_BASE && codePoint < LEVEL_BASE + 100) {
            offset = INLINE_LEVEL_OFFSET;
            index = codePoint - LEVEL_BASE;
        } else if (codePoint >= CLAN_BASE && codePoint < CLAN_BASE + 100) {
            offset = INLINE_CLAN_OFFSET;
            index = codePoint - CLAN_BASE;
        } else if (codePoint == CLAN_EMPTY_GLYPH) {
            return INLINE_AUX_BASE + variantIndex(texty)
                    * INLINE_AUX_VARIANT_GLYPH_COUNT + INLINE_AUX_CLAN_EMPTY_INDEX;
        } else {
            int suffixIndex = INLINE_DIGIT_SUFFIX_CHARS.indexOf(codePoint);
            if (suffixIndex < 0) {
                return codePoint;
            }
            return INLINE_AUX_BASE + variantIndex(texty)
                    * INLINE_AUX_VARIANT_GLYPH_COUNT + suffixIndex;
        }
        int variant = variantIndex(texty);
        return puaCodePoint(INLINE_START_INDEX + variant * INLINE_GLYPH_COUNT + offset + index);
    }

    private static final long[] COMPACT_DIVISORS = {
            1L, 1_000L, 1_000_000L, 1_000_000_000L, 1_000_000_000_000L
    };
    private static final String[] COMPACT_SUFFIXES = {"", "к", "м", "B", "T"};

    /**
     * Числа HUD: до тысячи без суффикса, затем K/M/B/T с тремя значащими
     * цифрами и русской десятичной запятой (например, 1,31к и 27,4к).
     */
    static String compactNumber(long value) {
        return compactNumber(value, 3);
    }

    private static String compactNumber(long value, int significantDigits) {
        int precision = Math.max(1, Math.min(3, significantDigits));
        BigDecimal absolute = BigDecimal.valueOf(value).abs();
        if (absolute.compareTo(BigDecimal.valueOf(1_000L)) < 0) {
            return Long.toString(value);
        }

        int unit = 1;
        while (unit < COMPACT_DIVISORS.length - 1
                && absolute.compareTo(BigDecimal.valueOf(COMPACT_DIVISORS[unit + 1])) >= 0) {
            unit++;
        }
        while (true) {
            BigDecimal scaled = absolute.divide(BigDecimal.valueOf(COMPACT_DIVISORS[unit]),
                    2, RoundingMode.HALF_UP);
            int decimalPlaces = scaled.compareTo(BigDecimal.TEN) < 0 ? precision - 1
                    : scaled.compareTo(BigDecimal.valueOf(100L)) < 0 ? precision - 2
                    : precision - 3;
            scaled = scaled.setScale(Math.max(0, decimalPlaces), RoundingMode.HALF_UP)
                    .stripTrailingZeros();
            if (scaled.compareTo(BigDecimal.valueOf(1_000L)) >= 0
                    && unit < COMPACT_DIVISORS.length - 1) {
                unit++;
                continue;
            }
            String number = scaled.toPlainString().replace('.', ',');
            return (value < 0 ? "-" : "") + number + COMPACT_SUFFIXES[unit];
        }
    }

    private String inlineText(String text, int texty) {
        StringBuilder shifted = new StringBuilder(text.length());
        for (int i = 0; i < text.length();) {
            int codePoint = text.codePointAt(i);
            int glyph = inlineGlyph(codePoint, texty);
            if (glyph == codePoint && Character.isBmpCodePoint(codePoint)
                    && TEXT_CHARS.indexOf((char) codePoint) >= 0) {
                glyph = textGlyph((char) codePoint, texty, true);
            }
            shifted.appendCodePoint(glyph);
            i += Character.charCount(codePoint);
        }
        return shifted.toString();
    }

    private String compactFraction(long value, long total, int maxWidth, int texty) {
        String fraction = "";
        for (int precision = 3; precision >= 1; precision--) {
            fraction = compactNumber(value, precision) + "/" + compactNumber(total, precision);
            if (width(inlineText(fraction, texty)) <= maxWidth) {
                break;
            }
        }
        return fraction;
    }

    private String moneyRow(long[] amounts, int precision) {
        char[] icons = {MONEY_COINS, MONEY_STAR, MONEY_GEM, MONEY_BATTLE};
        StringBuilder row = new StringBuilder();
        for (int i = 0; i < icons.length; i++) {
            if (i > 0) {
                row.append(pad(MONEY_COLUMN_GAP));
            }
            row.append(icons[i]).append(pad(MONEY_ICON_GAP))
                    .append(compactNumber(amounts[i], precision));
        }
        return row.toString();
    }

    private String fitMoneyRow(long[] amounts, int maxWidth, int texty) {
        String row = moneyRow(amounts, 3);
        for (int precision = 3; precision >= 1; precision--) {
            row = moneyRow(amounts, precision);
            if (width(inlineText(row, texty)) <= maxWidth) {
                break;
            }
        }
        return row;
    }

    /**
     * Три строки панели.
     *
     * <p>Первая - подложка-панель и поверх неё свиток, ник, номер уровня и
     * опыт дробью; эмблема слева заменяет текст класса. Вторая - номер уровня
     * клана, название и опыт клана дробью; третья - четыре валюты.</p>
     *
     * <p>Все три строки получают один и тот же сдвиг {@code P} и добиваются
     * до полной ширины панели, поэтому их центры совпадают. Начало текста
     * выбирается отдельно для класса с учётом ширины его эмблемы и декора.
     * Сдвиг панели от центра в конфиг не кладём: он в пикселях интерфейса и
     * при смене масштаба GUI меняется в разы.</p>
     *
     * @param layout геометрия под экран игрока (ширина интерфейса и отступ)
     * @param offsetY сдвиг текста и значков вниз относительно картинки
     *                панели, px (-100..100, команда {@code /hud offsety})
     * @param texty сдвиг текста вниз относительно значков, px (-100..100,
     *              команда {@code /hud texty}; цифры и малые значки следуют за текстом)
     * @param textx сдвиг всего текстового блока по горизонтали, px (-100..100,
     *              команда {@code /hud textx}; крупная эмблема остаётся на месте)
     */
    Component[] panel(HudProfile profile, String playerName, long level, long xp, long xpToNext,
                      HudLayout layout, int offsetY, int texty, int textx) {
        int classIndex = profile.classIndex();
        int panelOffset = Math.max(-PANEL_OFFSET_RANGE, Math.min(PANEL_OFFSET_RANGE, offsetY));
        int variant = panelOffset + PANEL_OFFSET_RANGE;
        int panelGlyph = puaCodePoint(PANEL_START_INDEX + variant * PANEL_CLASS_COUNT
                + classIndex);
        int panelWidth = width(panelGlyph);
        int contentLeft = CONTENT_LEFT + CLASS_TEXT_X_ADJUST[classIndex];
        int titleTexty = texty + CLASS_ROW_TEXT_Y_ADJUST[classIndex][0];
        int clanTexty = texty + CLASS_ROW_TEXT_Y_ADJUST[classIndex][1];
        int moneyTexty = texty + CLASS_ROW_TEXT_Y_ADJUST[classIndex][2];
        int textBudget = CONTENT_RIGHT - contentLeft - textx;
        int offset = layout.panelShift(panelWidth);

        // Строка 1: после эмблемы курсор возвращается к общей левой границе
        // текстовой полосы. Свиток, ник и уровень идут подряд; хвост сохраняет
        // одинаковую общую ширину всех трёх строк.
        String levelNumber = playerLevelGlyphs(
                Long.toString(Math.max(1L, Math.min(100L, level))), titleTexty);
        int xpBudget = Math.max(0, textBudget - width(MONEY_SCROLL) - ICON_GAP
                - width(levelNumber) - 2 * COLUMN_GAP);
        String xpFraction = compactFraction(xp, xpToNext, xpBudget, titleTexty);
        String playerTitle = playerName == null ? "" : playerName;
        boolean smallTitle = playerTitle.length() >= 11
                || textWidth(playerTitle, titleTexty)
                > titleBudget(levelNumber, xpFraction, false, contentLeft,
                        CONTENT_RIGHT, textx, titleTexty);
        int titleIconGap = smallTitle ? 1 : ICON_GAP;
        int titleColumnGap = smallTitle ? 2 : COLUMN_GAP;
        String title = fitTitle(playerTitle, levelNumber, xpFraction, titleTexty,
                smallTitle, contentLeft, CONTENT_RIGHT, textx);
        int titleW = width(MONEY_SCROLL) + titleIconGap
                + textWidth(title, titleTexty, smallTitle)
                + titleColumnGap + width(levelNumber) + titleColumnGap
                + width(inlineText(xpFraction, titleTexty));
        int titleTail = panelWidth - contentLeft - textx - titleW;

        Component first = Component.text(shift(offset), GLYPHS)
                .append(Component.text(glyphString(panelGlyph), GLYPHS))
                .append(Component.text(shift(-(panelWidth - contentLeft) + textx), GLYPHS))
                .append(Component.text(inlineText(String.valueOf(MONEY_SCROLL), titleTexty)
                        + pad(titleIconGap), GLYPHS))
                .append(Component.text(toGlyphs(title, titleTexty, smallTitle), GLYPHS))
                .append(Component.text(pad(titleColumnGap), GLYPHS))
                .append(Component.text(levelNumber, GLYPHS))
                .append(Component.text(pad(titleColumnGap)
                        + inlineText(xpFraction, titleTexty), GLYPHS))
                .append(Component.text(tail(titleTail), GLYPHS));

        // Строка 2: пустой щит клана, название и фиксированный опыт 0/0.
        // Строка 2 начинается на той же координате, что и строка 1.
        String clanIcon = inlineText(glyphString(CLAN_EMPTY_GLYPH), clanTexty);
        String clanXp = "0/0";
        String clanName = profile.clanName().isEmpty() ? "Без клана" : profile.clanName();
        int clanXpWidth = width(inlineText(clanXp, clanTexty));
        int clanBudget = textBudget - width(clanIcon) - 2 * COLUMN_GAP - clanXpWidth;
        while (textWidth(clanName, clanTexty) > clanBudget && !clanName.isEmpty()) {
            clanName = clanName.substring(0, clanName.length() - 1);
        }
        int clanW = width(clanIcon) + COLUMN_GAP + textWidth(clanName, clanTexty)
                + COLUMN_GAP + clanXpWidth;
        int clanTail = panelWidth - contentLeft - textx - clanW;
        Component second = Component.text(shift(offset) + pad(contentLeft) + shift(textx), GLYPHS)
                .append(Component.text(clanIcon, GLYPHS))
                .append(Component.text(pad(COLUMN_GAP), GLYPHS))
                .append(Component.text(toGlyphs(clanName, clanTexty), GLYPHS))
                .append(Component.text(pad(COLUMN_GAP) + inlineText(clanXp, clanTexty), GLYPHS))
                .append(Component.text(tail(clanTail), GLYPHS));

        // Строка 3: четыре валюты - значок и число; начинается под первой.
        String money = fitMoneyRow(new long[]{profile.coins(), profile.starCoins(),
                profile.nanogems(), profile.battlePoints()}, textBudget, moneyTexty);
        int moneyW = width(inlineText(money, moneyTexty));
        int moneyTail = panelWidth - contentLeft - textx - moneyW;
        Component third = Component.text(shift(offset) + pad(contentLeft) + shift(textx)
                + inlineText(money, moneyTexty) + tail(moneyTail), GLYPHS);

        return new Component[]{first, second, third};
    }

    /**
     * Строка хотбара (экшн-бар): полосы здоровья и энергии слева от хотбара,
     * их общий блок центрирован по высоте хотбара; компактные урон и защита
     * остаются у его левого края, квадраты способностей — справа.
     *
     * @param anchorX левый край строки относительно центра экрана, px
     *                (-91 - левый край хотбара)
     * @param fadeStep ступень затухания индикатора, -1 - индикатора нет
     * @param abilitySlots сколько квадратных значков способностей рисовать
     * @param layout геометрия под экран игрока
     * @param centerOffsetX сдвиг центральной способности по горизонтали
     * @param centerOffsetY сдвиг центральной способности по вертикали
     */
    Component hotbar(long health, long maxHealth, long energy, long maxEnergy,
                     long damage, long armor, long lastDamage, int fadeStep,
                     int aggressionTimer,
                     int anchorX, int abilitySlots, HudLayout layout,
                     int leftOffsetX, int leftOffsetY,
                     int rightOffsetX, int rightOffsetY,
                     int centerOffsetX, int centerOffsetY,
                     Map<String, int[]> elementOffsets) {
        int leftVariant = variantIndex(leftOffsetY);
        String healthRow = statusLane(health, maxHealth, true, elementOffsets,
                "hearthotbar", "healthbarhotbar");
        String energyRow = statusLane(energy, maxEnergy, false, elementOffsets,
                "energyhotbar", "energybarhotbar");
        int statusWidth = width(healthRow);

        // Повреждение и броня остаются в строке экшн-бара у левого края
        // хотбара; здоровье и энергия переносятся в две крупные полосы слева.
        StringBuilder detailsBuilder = new StringBuilder();
        int swordVariant = variantIndex(leftOffsetY
                + offset(elementOffsets, "swordhotbar", false));
        int shieldVariant = variantIndex(leftOffsetY
                + offset(elementOffsets, "shieldhotbar", false));
        detailsBuilder.append(positioned(glyphString(hotbarLeftGlyph(GEAR_SWORD, swordVariant)),
                        offset(elementOffsets, "swordhotbar", true)))
                .append(pad(ICON_GAP)).append(hotbarNumber(damage, leftVariant))
                .append(pad(COLUMN_GAP))
                .append(positioned(glyphString(hotbarLeftGlyph(GEAR_SHIELD, shieldVariant)),
                        offset(elementOffsets, "shieldhotbar", true)))
                .append(pad(ICON_GAP)).append(hotbarNumber(armor, leftVariant));
        if (fadeStep >= 0) {
            detailsBuilder.append(pad(COLUMN_GAP))
                    .append(indicator(lastDamage, fadeStep, leftVariant));
        }
        String details = detailsBuilder.toString();
        String body = healthRow + shift(-statusWidth) + energyRow
                + pad(STATUS_GROUP_GAP) + details;
        int bodyStartX = anchorX - statusWidth - STATUS_GROUP_GAP;

        // Полосы стоят слева от хотбара; hotbar-left-x всё ещё сдвигает их
        // вместе с остальными левыми показателями, не меняя ширину строки.
        StringBuilder line = new StringBuilder(shift(HudLayout.anchoredShift(
                bodyStartX, width(body), layout.interfaceWidth())));
        line.append(shift(leftOffsetX)).append(body).append(shift(-leftOffsetX));
        // Правый край хотбара - это +91 от центра; способности встают за ним.
        int slots = Math.max(0, Math.min(8, abilitySlots));
        if (slots > 0) {
            int bodyEnd = anchorX + width(details);
            line.append(pad(Math.max(0, 91 + 6 - bodyEnd)));
            line.append(shift(rightOffsetX));
            for (int i = 0; i < slots; i++) {
                String element = "ability" + (i + 1);
                int glyphVariant = variantIndex(rightOffsetY
                        + offset(elementOffsets, element, false));
                int glyph = puaCodePoint(HOTBAR_RIGHT_START_INDEX
                        + glyphVariant * HOTBAR_RIGHT_VARIANT_GLYPH_COUNT + i);
                line.append(positioned(glyphString(glyph),
                        offset(elementOffsets, element, true)));
            }
            line.append(shift(-rightOffsetX));
        }

        // Центральная квадратная способность всегда рисуется посередине строки.
        // Во время отката выбирается затемнённый BMP-глиф, а цифры накладываются
        // поверх него; компенсирующие сдвиги не меняют ширину всей строки.
        int lineWidth = width(line.toString());
        int centerVariant = variantIndex(centerOffsetY);
        int centerGlyph = aggressionTimer > 0
                ? HOTBAR_CENTER_DARK_BASE + centerVariant
                : puaCodePoint(HOTBAR_CENTER_START_INDEX + centerVariant);
        int centerWidth = width(centerGlyph);
        int centerShift = -(lineWidth + centerWidth) / 2 + centerOffsetX;
        line.append(shift(centerShift)).appendCodePoint(centerGlyph);
        if (aggressionTimer > 0) {
            String timer = centerTimerNumber(aggressionTimer, centerVariant);
            int timerWidth = width(timer);
            int overlayShift = -(centerWidth + timerWidth) / 2;
            line.append(shift(overlayShift)).append(timer)
                    .append(shift(-overlayShift - timerWidth));
        }
        line.append(shift(-centerShift - centerWidth));
        return Component.text(line.toString(), GLYPHS);
    }

    /** «-25♥» глифами ступени затухания (0 - полная яркость). */
    String indicator(long amount, int fadeStep, int leftVariant) {
        int step = Math.max(0, Math.min(FADE_STEPS - 1, fadeStep));
        int start = HOTBAR_LEFT_START_INDEX + leftVariant * HOTBAR_LEFT_VARIANT_GLYPH_COUNT
                + HOTBAR_LEFT_FADE_OFFSET + step * 12;
        StringBuilder builder = new StringBuilder();
        builder.appendCodePoint(puaCodePoint(start + 10)); // минус
        String compact = compactNumber(Math.max(0L, amount));
        for (int i = 0; i < compact.length(); i++) {
            char ch = compact.charAt(i);
            if (ch >= '0' && ch <= '9') {
                builder.appendCodePoint(puaCodePoint(start + ch - '0'));
            } else {
                builder.appendCodePoint(textGlyph(ch,
                        leftVariant - ICON_OFFSET_RANGE + HOTBAR_TEXT_BASELINE_OFFSET, true));
            }
        }
        builder.appendCodePoint(puaCodePoint(start + 11)); // сердце
        return builder.toString();
    }

    private int hotbarLeftGlyph(char glyph, int variant) {
        int index = glyph == GEAR_HEART ? 0 : glyph == GEAR_SWORD ? 1 : 2;
        return puaCodePoint(HOTBAR_LEFT_START_INDEX
                + variant * HOTBAR_LEFT_VARIANT_GLYPH_COUNT
                + HOTBAR_LEFT_GEAR_OFFSET + index);
    }

    private String statusLane(long value, long maximum, boolean health,
                              Map<String, int[]> offsets, String iconElement,
                              String barElement) {
        int iconY = statusVariantIndex(offset(offsets, iconElement, false));
        int icon = puaCodePoint(STATUS_Y_VARIANT_START_INDEX
                + iconY * STATUS_Y_VARIANT_STRIDE + (health ? 0 : 1));
        int desiredBarStart = STATUS_ICON_COLUMN_WIDTH + STATUS_ICON_GAP;
        int iconGap = Math.max(0, desiredBarStart - width(icon));
        int barY = offset(offsets, barElement, false);
        String bar = statusBar(value, maximum, health, barY);
        int iconX = offset(offsets, iconElement, true);
        int barX = offset(offsets, barElement, true);
        StringBuilder row = new StringBuilder();
        row.append(positioned(glyphString(icon), iconX)).append(pad(iconGap))
                .append(positioned(bar, barX));
        int rowWidth = width(row.toString());
        String fraction = statusFraction(value, maximum, health, barY);
        int textStart = desiredBarStart + (STATUS_BAR_WIDTH - width(fraction)) / 2 + barX;
        int fractionWidth = width(fraction);
        row.append(shift(textStart - rowWidth)).append(fraction)
                .append(shift(rowWidth - textStart - fractionWidth));
        return row.toString();
    }

    /** Apply an X translation around an item while preserving its layout advance. */
    private String positioned(String item, int x) {
        return x == 0 ? item : shift(x) + item + shift(-x);
    }

    private static int offset(Map<String, int[]> offsets, String key, boolean xAxis) {
        int[] pair = offsets.get(key);
        return pair == null ? 0 : pair[xAxis ? 0 : 1];
    }

    private String statusBar(long value, long maximum, boolean health, int yOffset) {
        int variant = statusVariantIndex(yOffset);
        int base = STATUS_Y_VARIANT_START_INDEX + variant * STATUS_Y_VARIANT_STRIDE
                + 2 + (health ? 0 : STATUS_BAR_STATE_COUNT);
        int filled = maximum <= 0L ? 0 : (int) Math.round(
                Math.max(0.0, Math.min(1.0, value / (double) maximum))
                        * STATUS_BAR_FILL_PIXELS);
        return glyphString(puaCodePoint(base + filled));
    }

    private String statusFraction(long value, long maximum, boolean health, int yOffset) {
        StringBuilder fraction = new StringBuilder();
        appendStatusNumber(fraction, value, health, yOffset);
        fraction.appendCodePoint(statusTextGlyph('/', health, yOffset));
        appendStatusNumber(fraction, maximum, health, yOffset);
        return fraction.toString();
    }

    private void appendStatusNumber(StringBuilder target, long value, boolean health,
                                    int yOffset) {
        String compact = compactNumber(Math.max(0L, value));
        for (int i = 0; i < compact.length(); i++) {
            target.appendCodePoint(statusTextGlyph(compact.charAt(i), health, yOffset));
        }
    }

    private static int statusTextGlyph(int codePoint, boolean health, int yOffset) {
        int index = STATUS_TEXT_CHARS.indexOf(codePoint);
        if (index < 0) {
            return inlineGlyph(codePoint, yOffset);
        }
        int variant = statusVariantIndex(yOffset);
        int start = STATUS_Y_VARIANT_START_INDEX + variant * STATUS_Y_VARIANT_STRIDE
                + 2 + 2 * STATUS_BAR_STATE_COUNT
                + (health ? 0 : STATUS_TEXT_CHARS.length());
        return puaCodePoint(start + index);
    }

    /** Число хотбара с компактными суффиксами и общим вертикальным сдвигом. */
    String hotbarNumber(long value, int variant) {
        String compact = compactNumber(value);
        StringBuilder builder = new StringBuilder(compact.length());
        for (int i = 0; i < compact.length(); i++) {
            builder.appendCodePoint(hotbarDigit(compact.charAt(i), variant));
        }
        return builder.toString();
    }

    private int hotbarDigit(char ch, int variant) {
        if (ch >= '0' && ch <= '9') {
            return puaCodePoint(HOTBAR_LEFT_START_INDEX
                    + variant * HOTBAR_LEFT_VARIANT_GLYPH_COUNT
                    + HOTBAR_LEFT_DIGIT_OFFSET + ch - '0');
        }
        int texty = Math.max(-ICON_OFFSET_RANGE, Math.min(ICON_OFFSET_RANGE,
                variant - ICON_OFFSET_RANGE + HOTBAR_TEXT_BASELINE_OFFSET));
        return inlineGlyph(ch, texty);
    }

    /** Цифры таймера со специальным вертикальным центром внутри центрального квадрата. */
    private String centerTimerNumber(int value, int variant) {
        String digits = Integer.toString(Math.max(0, value));
        int start = HOTBAR_CENTER_DIGIT_BASE + variant * HOTBAR_CENTER_DIGIT_COUNT;
        StringBuilder builder = new StringBuilder(digits.length());
        for (int i = 0; i < digits.length(); i++) {
            builder.append((char) (start + digits.charAt(i) - '0'));
        }
        return builder.toString();
    }

    /** Пустые глифы ровно на {@code pixels} пикселей. */
    String pad(int pixels) {
        StringBuilder builder = new StringBuilder();
        int left = Math.max(0, pixels);
        for (int blank : new int[]{6, 4, 2, 1}) {
            while (left >= blank) {
                builder.append(blankGlyph(blank));
                left -= blank;
            }
        }
        return builder.toString();
    }

    /** Сохраняет общую ширину строки даже если содержимое вышло за панель. */
    private String tail(int pixels) {
        return pad(Math.max(0, pixels)) + shift(Math.min(0, pixels));
    }

    private static char blankGlyph(int width) {
        return switch (width) {
            case 6 -> BLANK_6;
            case 4 -> BLANK_4;
            case 2 -> BLANK_2;
            default -> BLANK_1;
        };
    }

    /** Сдвиг курсора на {@code pixels}: положительный - вправо, отрицательный - влево. */
    String shift(int pixels) {
        int value = Math.max(-HudLayout.MAX_SHIFT, Math.min(HudLayout.MAX_SHIFT, pixels));
        if (value == 0) {
            return "";
        }
        StringBuilder builder = new StringBuilder();
        int left = Math.abs(value);
        char base = value < 0 ? SHIFT_LEFT : SHIFT_RIGHT;
        for (int bit = SHIFT_BITS; bit >= 0; bit--) {
            if ((left & (1 << bit)) != 0) {
                builder.append((char) (base + bit));
            }
        }
        return builder.toString();
    }
}
