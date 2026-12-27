<?php
/**
 * Offline contract test for the native commerce observer. No WordPress boot,
 * network, database, customer data, WooPayments or real order is involved.
 */
define( 'ABSPATH', __DIR__ );
define( 'HOUR_IN_SECONDS', 3600 );

function add_action( $hook, $callback, $priority = 10 ) { $GLOBALS['hooks'][$hook] = $callback; }
function is_checkout() { return $GLOBALS['is_checkout']; }
function is_order_received_page() { return $GLOBALS['is_receipt']; }
function is_wc_endpoint_url() { return $GLOBALS['is_endpoint']; }
function WC() { return (object) array( 'cart' => $GLOBALS['cart'] ); }
function wc_get_order( $id ) { return $GLOBALS['orders'][$id] ?? false; }
function get_woocommerce_currency() { return 'USD'; }
function wc_get_price_decimals() { return 2; }
function wp_json_encode( $value, $flags = 0 ) { return json_encode( $value, $flags ); }
function wp_strip_all_tags( $value ) { return strip_tags( $value ); }

final class WC_Product {
    public function __construct( private int $id, private string $sku ) {}
    public function get_id() { return $this->id; }
    public function get_sku() { return $this->sku; }
    public function get_name() { return 'Test tool'; }
}
final class FixtureCart {
    public function __construct( private array $items ) {}
    public function is_empty() { return ! $this->items; }
    public function get_cart() { return $this->items; }
}
final class FixtureLine {
    public function __construct( private WC_Product $product, private int $quantity, private string $total, private int $variation = 0 ) {}
    public function get_product_id() { return $this->product->get_id(); }
    public function get_variation_id() { return $this->variation; }
    public function get_product() { return $this->product; }
    public function get_name() { return '<b>Test tool</b>'; }
    public function get_quantity() { return $this->quantity; }
    public function get_total() { return $this->total; }
}
final class WC_Order {
    public function __construct( private int $id, private bool $paid, private int $age, private string $createdVia, private array $items ) {}
    public function get_id() { return $this->id; }
    public function is_paid() { return $this->paid; }
    public function get_date_paid() { return $this->paid ? new DateTimeImmutable( '@' . ( time() - $this->age ) ) : null; }
    public function get_created_via() { return $this->createdVia; }
    public function get_items() { return $this->items; }
    public function get_currency() { return 'USD'; }
    public function get_total_tax() { return '2.25'; }
    public function get_shipping_total() { return '5.00'; }
}

function check( bool $condition, string $reason ) { if ( ! $condition ) throw new RuntimeException( $reason ); }
function render( string $hook, ...$args ) {
    ob_start();
    call_user_func( $GLOBALS['hooks'][$hook], ...$args );
    return ob_get_clean();
}
function event_payload( string $script ) {
    check( str_contains( $script, 'window.dataLayer.push({ecommerce:null});' ), 'Prior ecommerce state not cleared' );
    check( 1 === preg_match( '~window\.dataLayer\.push\((\{"event":.*?\})\);\}catch~s', $script, $matches ), 'Missing or malformed ecommerce event' );
    return json_decode( $matches[1], true, 512, JSON_THROW_ON_ERROR );
}

require dirname( __DIR__, 3 ) . '/drywalltoolbox/wp/wp-content/mu-plugins/dtb-marketing/Analytics/CommerceMeasurement.php';

$tool = new WC_Product( 100, 'FIXTURE-A' );
$variant = new WC_Product( 101, 'FIXTURE-B' );
$cartRows = array( array( 'data' => $tool, 'quantity' => 2, 'line_total' => '18.00' ) );
$GLOBALS['is_checkout'] = true;
$GLOBALS['is_receipt'] = false;
$GLOBALS['is_endpoint'] = false;
$GLOBALS['cart'] = new FixtureCart( $cartRows );
$checkout = event_payload( render( 'wp_footer' ) );
check( 'begin_checkout' === $checkout['event'], 'Missing checkout event' );
check( 18.0 === (float) $checkout['ecommerce']['value'], 'Incorrect cart value after discounts' );
check( 9.0 === (float) $checkout['ecommerce']['items'][0]['price'], 'Incorrect unit value' );
check( 2.0 === (float) $checkout['ecommerce']['items'][0]['quantity'], 'Incorrect item quantity' );
$GLOBALS['cart'] = new FixtureCart( array() );
check( '' === render( 'wp_footer' ), 'Empty cart emitted checkout' );
$GLOBALS['cart'] = new FixtureCart( array( array( 'data' => $tool, 'quantity' => 0, 'line_total' => '18.00' ) ) );
check( '' === render( 'wp_footer' ), 'Invalid cart item emitted checkout' );
$GLOBALS['cart'] = new FixtureCart( $cartRows );
$GLOBALS['is_endpoint'] = true;
check( '' === render( 'wp_footer' ), 'Other checkout endpoint emitted checkout' );
$GLOBALS['is_endpoint'] = false;
$GLOBALS['is_checkout'] = false;
check( '' === render( 'wp_footer' ), 'Non-checkout page emitted checkout' );
$GLOBALS['is_checkout'] = true;
$GLOBALS['is_receipt'] = true;
check( '' === render( 'wp_footer' ), 'Receipt emitted checkout' );

$lines = array( new FixtureLine( $tool, 2, '18.00' ), new FixtureLine( $variant, 1, '7.50', 101 ) );
$GLOBALS['orders'] = array(
    201 => new WC_Order( 201, false, 10, 'store-api', $lines ),
    202 => new WC_Order( 202, true, 3700, 'store-api', $lines ),
    203 => new WC_Order( 203, true, 10, 'admin', $lines ),
    204 => new WC_Order( 204, true, 10, 'store-api', array() ),
    205 => new WC_Order( 205, true, 10, 'store-api', $lines ),
);
foreach ( array( 200, 201, 202, 203, 204 ) as $id ) check( '' === render( 'woocommerce_thankyou', $id ), 'Ineligible order emitted purchase: ' . $id );
$GLOBALS['is_receipt'] = false;
check( '' === render( 'woocommerce_thankyou', 205 ), 'Non-receipt emitted purchase' );
$GLOBALS['is_receipt'] = true;
$purchase = event_payload( render( 'woocommerce_thankyou', 205 ) );
check( 'purchase' === $purchase['event'], 'Missing confirmed purchase' );
$p = $purchase['ecommerce'];
check( '205' === $p['transaction_id'] && 'USD' === $p['currency'], 'Incorrect transaction identity or currency' );
check( 25.5 === (float) $p['value'] && 2.25 === (float) $p['tax'] && 5.0 === (float) $p['shipping'], 'Revenue must exclude tax and shipping' );
check( count( $p['items'] ) === 2 && 'FIXTURE-B' === $p['items'][1]['item_id'], 'Missing or incorrect variant item' );
check( array_keys( $p ) === array( 'transaction_id', 'currency', 'value', 'tax', 'shipping', 'items' ), 'Unexpected purchase fields' );
check( '' === render( 'woocommerce_thankyou', 205 ), 'Same render emitted duplicate purchase' );

echo "PASS: nonempty checkout, failure/exclusion guards, paid receipt totals, stable transaction ID, same-render deduplication. Offline fixtures only.\n";
