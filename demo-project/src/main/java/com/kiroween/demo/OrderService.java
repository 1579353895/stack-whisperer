package com.kiroween.demo;

public class OrderService {

    private final InventoryChecker inventory = new InventoryChecker();

    /** Places an order, failing if there isn't enough stock. */
    public void placeOrder(String itemId, int quantity) {
        // BUG: getStock() returns null for unknown items; auto-unboxing it
        // into an int throws a NullPointerException instead of a clear
        // "unknown item" error.
        int available = inventory.getStock(itemId);
        if (available < quantity) {
            throw new IllegalStateException("Not enough stock for " + itemId);
        }
        System.out.println("Order placed for " + quantity + " x " + itemId);
    }
}
