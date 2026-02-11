export interface Product {
    shopify_id: string;
    title: string;
    handle: string;
    price: string;
    image_url: string;
    currency: string;
    status: string;
    description: string;
    [key: string]: any;
}

export interface CartItem extends Product {
    quantity: number;
}
