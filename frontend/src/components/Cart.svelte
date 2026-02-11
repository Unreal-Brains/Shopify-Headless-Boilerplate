<script>
    import {
        cart,
        removeFromCart,
        updateQuantity,
        clearCart,
    } from "../store/cart.js";

    $: total = $cart.reduce(
        (acc, item) => acc + parseFloat(item.price) * item.quantity,
        0,
    );

    $: currency = $cart.length > 0 ? $cart[0].currency : "INR";

    const formatPrice = (price, curr) => {
        return new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: curr || "INR",
        }).format(price);
    };

    async function handleCheckout() {
        if ($cart.length === 0) return;

        const shopUrl = $cart[0].shop_url;

        // 1. Try Storefront API (Headless Preferred)
        try {
            const statusResp = await fetch(
                `http://localhost:8000/api/shop/status?shop_url=${shopUrl}`,
            );
            const statusData = await statusResp.json();
            const storefrontToken = statusData.storefront_access_token;

            if (storefrontToken) {
                const query = `
                    mutation checkoutCreate($input: CheckoutCreateInput!) {
                        checkoutCreate(input: $input) {
                            checkout { webUrl }
                            checkoutUserErrors { message }
                        }
                    }
                `;
                const variables = {
                    input: {
                        lineItems: $cart.map((item) => ({
                            variantId: item.shopify_variant_id,
                            quantity: item.quantity,
                        })),
                    },
                };

                const sfResp = await fetch(
                    `https://${shopUrl}/api/2025-01/graphql.json`,
                    {
                        method: "POST",
                        headers: {
                            "X-Shopify-Storefront-Access-Token":
                                storefrontToken,
                            "Content-Type": "application/json",
                        },
                        body: JSON.stringify({ query, variables }),
                    },
                );

                const sfData = await sfResp.json();
                if (sfData.data?.checkoutCreate?.checkout?.webUrl) {
                    window.location.href =
                        sfData.data.checkoutCreate.checkout.webUrl;
                    return;
                }
            }
        } catch (e) {
            console.error(
                "Storefront checkout failed, using permalink fallback",
                e,
            );
        }

        // 2. Fallback to Permalink
        const lineItems = $cart
            .map((item) => {
                const id = item.shopify_variant_id.split("/").pop();
                return `${id}:${item.quantity}`;
            })
            .join(",");

        const checkoutUrl = `https://${shopUrl}/cart/${lineItems}`;
        window.location.href = checkoutUrl;
    }
</script>

<div class="max-w-4xl mx-auto py-20 px-4">
    <div class="flex items-center justify-between mb-16">
        <div>
            <h1 class="text-5xl font-black text-slate-900 leading-tight">
                Shopping <span
                    class="bg-gradient-to-r from-sky-600 to-indigo-600 bg-clip-text text-transparent"
                    >Bag</span
                >
            </h1>
            <p
                class="text-slate-500 font-bold uppercase tracking-widest text-[10px] mt-2"
            >
                {$cart.length} items ready for checkout
            </p>
        </div>

        {#if $cart.length > 0}
            <button
                on:click={clearCart}
                class="px-4 py-2 text-xs font-black text-slate-400 hover:text-rose-500 uppercase tracking-tighter transition-colors flex items-center gap-2"
            >
                <svg
                    xmlns="http://www.w3.org/2000/svg"
                    class="h-4 w-4"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                >
                    <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="2"
                        d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v2m3 3h-3m3 0h3"
                    />
                </svg>
                Empty Bag
            </button>
        {/if}
    </div>

    {#if $cart.length === 0}
        <div
            class="bg-white border-2 border-dashed border-slate-200 rounded-[40px] p-24 text-center"
        >
            <div class="text-8xl mb-8 grayscale">🛒</div>
            <h2 class="text-3xl font-black text-slate-900 mb-4">
                Your bag is empty
            </h2>
            <p class="text-slate-500 font-medium mb-10 max-w-sm mx-auto">
                Discover our latest collections and find something you'll love.
            </p>
            <a
                href="/"
                class="inline-block px-10 py-5 bg-slate-900 hover:bg-slate-800 text-white font-black rounded-2xl transform transition active:scale-95 shadow-xl shadow-slate-200"
            >
                Start Exploring
            </a>
        </div>
    {:else}
        <div class="space-y-4">
            {#each $cart as item (item.shopify_id)}
                <div
                    class="bg-white border border-slate-200 rounded-3xl p-6 flex items-center gap-8 group hover:shadow-xl hover:shadow-slate-100 transition-all duration-500"
                >
                    <div
                        class="w-28 h-28 rounded-2xl overflow-hidden bg-slate-50 flex-shrink-0 border border-slate-100 shadow-sm relative"
                    >
                        {#if item.image_url}
                            <img
                                src={item.image_url}
                                alt={item.title}
                                class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-700"
                            />
                        {/if}
                    </div>

                    <div class="flex-grow">
                        <div
                            class="text-slate-400 text-[10px] font-bold uppercase tracking-widest mb-1"
                        >
                            {item.shop_url}
                        </div>
                        <h3 class="text-xl font-black text-slate-900 mb-2">
                            {item.title}
                        </h3>
                        <div class="text-lg font-bold text-slate-900 italic">
                            {formatPrice(item.price, item.currency)}
                        </div>
                    </div>

                    <div
                        class="flex items-center gap-4 bg-slate-50 rounded-2xl p-2 border border-slate-100"
                    >
                        <button
                            on:click={() =>
                                updateQuantity(
                                    item.shopify_id,
                                    Math.max(1, item.quantity - 1),
                                )}
                            class="w-10 h-10 flex items-center justify-center rounded-xl hover:bg-white text-slate-400 hover:text-slate-900 transition-colors font-black"
                            >-</button
                        >
                        <span
                            class="text-slate-900 font-black w-6 text-center text-lg"
                            >{item.quantity}</span
                        >
                        <button
                            on:click={() =>
                                updateQuantity(
                                    item.shopify_id,
                                    item.quantity + 1,
                                )}
                            class="w-10 h-10 flex items-center justify-center rounded-xl hover:bg-white text-slate-400 hover:text-slate-900 transition-colors font-black"
                            >+</button
                        >
                    </div>

                    <button
                        on:click={() => removeFromCart(item.shopify_id)}
                        class="p-4 text-slate-300 hover:text-rose-500 transition-all transform hover:scale-110"
                    >
                        <svg
                            xmlns="http://www.w3.org/2000/svg"
                            class="h-6 w-6"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                        >
                            <path
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                stroke-width="2"
                                d="M6 18L18 6M6 6l12 12"
                            />
                        </svg>
                    </button>
                </div>
            {/each}
        </div>

        <div
            class="mt-16 pt-10 border-t border-slate-100 flex flex-col items-end"
        >
            <div
                class="flex items-end gap-10 mb-10 w-full justify-between px-4"
            >
                <div class="text-left">
                    <div
                        class="text-slate-400 font-bold uppercase tracking-widest text-[10px] mb-1"
                    >
                        Subtotal
                    </div>
                    <div class="text-sm font-medium text-slate-500">
                        Taxes calculated at checkout
                    </div>
                </div>
                <div class="text-5xl font-black text-slate-900 italic">
                    {formatPrice(total, currency)}
                </div>
            </div>

            <button
                on:click={handleCheckout}
                class="w-full py-6 bg-slate-900 hover:bg-slate-800 text-white font-black text-2xl rounded-[24px] shadow-2xl shadow-slate-200 transform transition active:scale-95 flex items-center justify-center gap-4"
            >
                Secure Checkout
                <svg
                    xmlns="http://www.w3.org/2000/svg"
                    class="h-6 w-6"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                >
                    <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="3"
                        d="M14 5l7 7m0 0l-7 7m7-7H3"
                    />
                </svg>
            </button>
            <p class="mt-6 text-slate-400 text-xs font-medium">
                Powered by Shopify Secure Checkout
            </p>
        </div>
    {/if}
</div>
