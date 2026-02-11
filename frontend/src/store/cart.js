import { writable } from 'svelte/store';

const isBrowser = typeof window !== 'undefined';

const initialCart = isBrowser ? JSON.parse(localStorage.getItem('cart') || '[]') : [];

export const cart = writable(initialCart);

if (isBrowser) {
    cart.subscribe(value => {
        localStorage.setItem('cart', JSON.stringify(value));
    });
}

export function addToCart(product) {
    cart.update(items => {
        const existingItem = items.find(item => item.shopify_id === product.shopify_id);
        if (existingItem) {
            return items.map(item =>
                item.shopify_id === product.shopify_id
                    ? { ...item, quantity: item.quantity + 1 }
                    : item
            );
        }
        return [...items, { ...product, quantity: 1 }];
    });
}

export function removeFromCart(shopify_id) {
    cart.update(items => items.filter(item => item.shopify_id !== shopify_id));
}

export function clearCart() {
    cart.set([]);
}

export function updateQuantity(shopify_id, quantity) {
    cart.update(items => items.map(item =>
        item.shopify_id === shopify_id ? { ...item, quantity } : item
    ));
}
