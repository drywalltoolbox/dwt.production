<?php
/**
 * Native checkout measurement. Never mutates cart, payment, or order state.
 */
defined( 'ABSPATH' ) || exit;

final class DTB_Commerce_Measurement {
    private static function emit( $event, array $ecommerce ) {
        // Keep the data layer inert by itself: GTM controls consent and destination.
        if ( empty( $ecommerce['items'] ) ) {
            return;
        }
        $payload = wp_json_encode( array( 'event' => $event, 'ecommerce' => $ecommerce ), JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT );
        if ( ! $payload ) {
            return;
        }
        echo '<script>try{window.dataLayer=window.dataLayer||[];window.dataLayer.push({ecommerce:null});window.dataLayer.push(' . $payload . ');}catch(e){}</script>'; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- JSON_HEX_* encodes script delimiters.
    }

    private static function item( $product, $name, $id, $quantity, $total ) {
        $qty = (float) $quantity;
        if ( $qty <= 0 || ! is_numeric( $total ) || (float) $total < 0 || ! $id ) {
            return null;
        }
        $sku = $product instanceof WC_Product ? $product->get_sku() : '';
        return array(
            'item_id' => (string) ( $sku ?: $id ),
            'item_name' => wp_strip_all_tags( (string) $name ),
            'price' => round( (float) $total / $qty, 6 ),
            'quantity' => $qty,
        );
    }

    public static function checkout() {
        try {
            self::checkout_event();
        } catch ( Throwable $error ) {
            // Analytics must not interrupt the checkout document.
        }
    }

    public static function purchase( $order_id ) {
        try {
            self::purchase_event( $order_id );
        } catch ( Throwable $error ) {
            // Never propagate an analytics failure into the receipt response.
        }
    }

    private static function checkout_event() {
        if ( ! function_exists( 'is_checkout' ) || ! is_checkout() || is_order_received_page() || is_wc_endpoint_url() || ! function_exists( 'WC' ) || ! WC()->cart || WC()->cart->is_empty() ) {
            return;
        }
        $items = array();
        $value = 0.0;
        foreach ( WC()->cart->get_cart() as $row ) {
            $product = $row['data'] ?? null;
            if ( ! $product instanceof WC_Product || ! isset( $row['line_total'] ) ) {
                return;
            }
            $item = self::item( $product, $product->get_name(), $product->get_id(), $row['quantity'] ?? 0, $row['line_total'] );
            if ( ! $item ) {
                return;
            }
            $items[] = $item;
            $value += (float) $row['line_total'];
        }
        self::emit( 'begin_checkout', array( 'currency' => get_woocommerce_currency(), 'value' => round( $value, wc_get_price_decimals() ), 'items' => $items ) );
    }

    private static function purchase_event( $order_id ) {
        static $emitted = array();
        if ( ! function_exists( 'is_order_received_page' ) || ! is_order_received_page() || isset( $emitted[ $order_id ] ) ) {
            return;
        }
        // Woo's thank-you block only invokes this hook after order access has
        // been verified. Never emit from order history, REST or payment clicks.
        $order = wc_get_order( $order_id );
        if ( ! $order instanceof WC_Order || ! $order->is_paid() || ! $order->get_date_paid() || ! in_array( $order->get_created_via(), array( 'checkout', 'store-api' ), true ) ) {
            return;
        }
        $age = time() - $order->get_date_paid()->getTimestamp();
        // Avoid re-introducing historical purchases from old receipt URLs.
        if ( $age < 0 || $age > HOUR_IN_SECONDS ) {
            return;
        }
        $items = array();
        $value = 0.0;
        foreach ( $order->get_items() as $line ) {
            $id = $line->get_variation_id() ?: $line->get_product_id();
            $item = self::item( $line->get_product(), $line->get_name(), $id, $line->get_quantity(), $line->get_total() );
            if ( ! $item ) {
                return;
            }
            $items[] = $item;
            $value += (float) $line->get_total();
        }
        if ( ! $items ) {
            return;
        }
        $emitted[ $order_id ] = true;
        self::emit( 'purchase', array(
            'transaction_id' => (string) $order->get_id(),
            'currency' => $order->get_currency(),
            'value' => round( $value, wc_get_price_decimals() ),
            'tax' => (float) $order->get_total_tax(),
            'shipping' => (float) $order->get_shipping_total(),
            'items' => $items,
        ) );
    }
}

add_action( 'wp_footer', array( 'DTB_Commerce_Measurement', 'checkout' ), 20 );
add_action( 'woocommerce_thankyou', array( 'DTB_Commerce_Measurement', 'purchase' ), 20 );
