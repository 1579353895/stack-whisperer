package com.kiroween.demo;

import java.util.HashMap;
import java.util.Map;

/** Tracks stock counts for items. Returns null for unknown items. */
public class InventoryChecker {

    private final Map<String, Integer> stock = new HashMap<>();

    public InventoryChecker() {
        stock.put("WIDGET", 10);
        stock.put("GADGET", 0);
    }

    /** Returns the stock count for an item, or null if the item is unknown. */
    public Integer getStock(String itemId) {
        return stock.get(itemId);
    }
}
