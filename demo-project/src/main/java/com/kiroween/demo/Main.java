package com.kiroween.demo;

public class Main {
    public static void main(String[] args) {
        OrderService orderService = new OrderService();
        // "PUMPKIN" isn't in stock, so getStock() returns null and this
        // crashes with a NullPointerException.
        orderService.placeOrder("PUMPKIN", 3);
    }
}
