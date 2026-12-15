<?php
/**
 * DTB branded WooCommerce customer password-reset email.
 * Preserve WooCommerce's native password-reset key, user ID and login contract.
 *
 * @package DrywalltoolboxCommerce
 */
defined( 'ABSPATH' ) || exit;
require_once dirname( __DIR__, 2 ) . '/AccountPresentation.php';

do_action( 'woocommerce_email_header', $email_heading, $email );

$reset_url = add_query_arg(
	[
		'key' => $reset_key,
		'id' => $user_id,
		'login' => rawurlencode( $user_login ),
	],
	wc_get_endpoint_url( 'lost-password', '', wc_get_page_permalink( 'myaccount' ) )
);

// The custom DTB auth endpoint supplies its SPA reset URL while preserving
// WooCommerce's account reset URL for native reset-password notifications.
$action_url = ! empty( $dtb_reset_url ) ? (string) $dtb_reset_url : (string) $reset_url;

echo \DTB\Commerce\Email\dtb_email_password_reset_content( (string) $user_display_name, $action_url ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped

if ( ! empty( $additional_content ) ) {
	echo '<table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%"><tr><td class="email-additional-content">';
	echo wp_kses_post( wpautop( wptexturize( $additional_content ) ) );
	echo '</td></tr></table>';
}

do_action( 'woocommerce_email_footer', $email );
