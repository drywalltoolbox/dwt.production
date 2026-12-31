<?php
/** Standalone contract test; run once for each supported scenario. */
define( 'ABSPATH', __DIR__ );
$scenario = $argv[1] ?? '';
if ( ! in_array( $scenario, [ 'healthy', 'scheduler_missing', 'table_missing', 'woocommerce_missing' ], true ) ) {
	fwrite( STDERR, "Unknown scenario\n" );
	exit( 2 );
}
function add_action( ...$args ): void {}
if ( 'scheduler_missing' !== $scenario ) {
	function as_schedule_single_action(): void {}
}
if ( 'woocommerce_missing' !== $scenario ) {
	function wc_get_order(): void {}
}
class WP_REST_Response {
	public function __construct( public array $data, public int $status ) {}
}
class RepairHealthTestDb {
	public string $prefix = 'wp_';
	public function get_var( string $query ): string {
		global $scenario;
		return 'table_missing' === $scenario ? '' : 'wp_dtb_repair_events';
	}
}
$wpdb = new RepairHealthTestDb();
require __DIR__ . '/../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-repair-service/Rest/RepairHealthController.php';
$response = dtb_repair_rest_health();
$expected_healthy = 'healthy' === $scenario;
if ( $response->data['healthy'] !== $expected_healthy || $response->status !== ( $expected_healthy ? 200 : 503 ) ) {
	fwrite( STDERR, "Unexpected health result for {$scenario}\n" );
	exit( 1 );
}
if ( 'not_configured' !== $response->data['checks']['veeqo'] || 'native_connector' !== $response->data['checks']['quickbooks'] ) {
	fwrite( STDERR, "Unexpected optional integration status\n" );
	exit( 1 );
}
echo "{$scenario}: passed\n";
