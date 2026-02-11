import { writable } from 'svelte/store';

const isBrowser = typeof window !== 'undefined';

// Initialize from local storage
const initialCart = isBrowser ? JSON.parse(localStorage.getItem('cart') || '[]') : [];

export const cart = writable(initialCart);

if (isBrowser) {
    cart.subscribe(value => {
        localStorage.setItem('cart', JSON.stringify(value));
        // Dispatch custom event for vanilla JS listeners (like in Layout.astro)
        window.dispatchEvent(new CustomEvent('cart-updated'));
    });
}

export const addToCart = (product) => {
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
};

export const removeFromCart = (shopify_id) => {
    cart.update(items => items.filter(item => item.shopify_id !== shopify_id));
};

export const clearCart = () => {
    cart.set([]);
};

export const updateQuantity = (shopify_id, quantity) => {
    cart.update(items => items.map(item =>
        item.shopify_id === shopify_id ? { ...item, quantity: Math.max(1, quantity) } : item
    ));
};
