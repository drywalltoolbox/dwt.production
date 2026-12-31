<?php
/** Verify notification labels and redacted invalid-recipient diagnostics. */
define( 'ABSPATH', __DIR__ );
function add_action( ...$args ): void {}
function __( string $text, string $domain = '' ): string { return $text; }
function is_email( string $value ): bool { return false; }
function get_post( int $id ): object { return (object) [ 'post_type' => 'dtb_repair_request' ]; }
function get_post_meta( int $id, string $key, bool $single ): string { return ''; }
function sanitize_email( string $value ): string { return $value; }
function sanitize_text_field( string $value ): string { return $value; }
function wp_kses_post( string $value ): string { return $value; }
function add_query_arg( array $args, string $url ): string { return $url; }
function home_url( string $path ): string { return 'https://example.invalid' . $path; }
function apply_filters( string $name, mixed $value ): mixed { return $value; }
function admin_url( string $path ): string { return 'https://example.invalid/admin'; }
function get_bloginfo( string $field ): string { return 'Test'; }
function dtb_repair_append_event( int $id, string $type, array $data ): void { $GLOBALS['test_events'][] = [ $id, $type, $data ]; }
require __DIR__ . '/../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-repair-service/Tracking/RepairCustomerTimeline.php';
require __DIR__ . '/../../../drywalltoolbox/wp/wp-content/mu-plugins/dtb-repair-service/Infrastructure/RepairNotificationDispatcher.php';
if ( 'Email accepted for sending' !== dtb_repair_event_label( 'notification.email.sent' ) || 'Email could not be sent' !== dtb_repair_event_label( 'notification.email.failed' ) ) {
	fwrite( STDERR, "Unexpected notification labels\n" );
	exit( 1 );
}
$log = tempnam( sys_get_temp_dir(), 'dtb-repair-log-' );
if ( false === $log ) { exit( 1 ); }
ini_set( 'log_errors', '1' );
ini_set( 'error_log', $log );
$recipient = 'invalid-recipient@example.invalid';
$result = dtb_repair_send_email( $recipient, 'repair-submitted-customer', [ 'repair_id' => 123 ] );
$contents = file_get_contents( $log );
unlink( $log );
if ( false !== $result || false === $contents || str_contains( $contents, $recipient ) || ! str_contains( $contents, 'repair #123' ) ) {
	fwrite( STDERR, "Invalid-recipient diagnostic was not correctly redacted\n" );
	exit( 1 );
}
$log = tempnam( sys_get_temp_dir(), 'dtb-repair-log-' );
if ( false === $log ) { exit( 1 ); }
ini_set( 'error_log', $log );
$GLOBALS['test_events'] = [];
dtb_repair_dispatch_notification( 123, 'repair-submitted-customer' );
unlink( $log );
$expected = [ 123, 'notification.email.failed', [ 'visibility' => 'operator', 'payload' => [ 'template' => 'repair-submitted-customer', 'reason' => 'missing_recipient' ] ] ];
if ( [ $expected ] !== $GLOBALS['test_events'] ) {
	fwrite( STDERR, "Missing recipient was not recorded as an operator failure\n" );
	exit( 1 );
}
echo "Repair notification diagnostics passed\n";
