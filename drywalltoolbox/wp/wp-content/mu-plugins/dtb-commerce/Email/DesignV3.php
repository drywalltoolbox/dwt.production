<?php
/** DTB canonical WooCommerce email presentation primitives. @package DrywalltoolboxCommerce */
namespace DTB\Commerce\Email;
defined( 'ABSPATH' ) || exit;

function dtb_email_v3_tokens(): array {
	return [
		'shell_width'=>680,'content_width'=>592,'shell_percent'=>100,'content_percent'=>87,
		'header_pad_y'=>0,'header_pad_x'=>0,'logo_width'=>190,'rail_x'=>48,
		'hero_pad_top'=>24,'hero_pad_bottom'=>22,'progress_diameter'=>54,
		'card_radius'=>8,'card_border'=>'#dce3ed','outer_bg'=>'#eef3f7','shell_bg'=>'#ffffff',
		'header_bg'=>'#061524','panel_bg'=>'#ffffff','panel_bg_alt'=>'#f4f7fa','text'=>'#071b45',
		'text_muted'=>'#65738f','text_dim'=>'#78859d','accent'=>'#2255ee','accent_soft'=>'#edf4ff','divider'=>'#d7dee8',
	];
}

function dtb_email_v3_font(): string {
	return function_exists( 'dtb_email_font_stack' ) ? \dtb_email_font_stack() : "'Geist',Arial,sans-serif";
}

function dtb_email_v4_is_order_family( $email ): bool {
	$id = is_object( $email ) && isset( $email->id ) ? (string) $email->id : (string) $email;
	return in_array( $id, [
		'customer_processing_order','customer_completed_order','customer_on_hold_order','customer_cancelled_order',
		'customer_failed_order','customer_refunded_order','customer_invoice','customer_fulfillment_created','customer_fulfillment_updated',
	], true );
}

/**
 * Canonical DTB order progress bar.
 *
 * The component intentionally mirrors the approved mockup: large milestone nodes sit directly on a
 * thick continuous rail, the active milestone receives a double-ring treatment, and each milestone
 * has a primary label plus optional secondary context. Nested tables keep the geometry stable in
 * Gmail/Outlook without flexbox, grid, absolute positioning, or pseudo-elements.
 */
function dtb_email_v4_progress_bar( array $steps, ?int $active_index = null ): string {
	if ( empty( $steps ) ) { return ''; }
	$font  = dtb_email_v3_font();
	$count = count( $steps );
	if ( null === $active_index ) {
		$active_index = 0;
		foreach ( $steps as $i => $step ) {
			if ( in_array( (string) ( $step['state'] ?? '' ), [ 'done', 'active', 'warning' ], true ) ) {
				$active_index = (int) $i;
			}
		}
	}

	$milestone_cells = '';
	$label_cells     = '';
	foreach ( $steps as $i => $step ) {
		$state  = (string) ( $step['state'] ?? 'upcoming' );
		$glyph  = (string) ( $step['glyph'] ?? ( 'done' === $state ? '&#10003;' : (string) ( $i + 1 ) ) );
		$label  = (string) ( $step['label'] ?? '' );
		$detail = (string) ( $step['detail'] ?? '' );

		if ( 'done' === $state ) {
			$node_bg='#2255ee'; $node_border='#2255ee'; $node_fg='#ffffff'; $label_fg='#071b45'; $detail_fg='#64748b';
		} elseif ( 'active' === $state ) {
			$node_bg='#071827'; $node_border='#2255ee'; $node_fg='#ffffff'; $label_fg='#071b45'; $detail_fg='#52627e';
		} elseif ( 'warning' === $state ) {
			$node_bg='#2b1c08'; $node_border='#d58a20'; $node_fg='#ffd38a'; $label_fg='#8c5210'; $detail_fg='#775e3a';
		} else {
			$node_bg='#263746'; $node_border='#697886'; $node_fg='#9aa8b5'; $label_fg='#52627e'; $detail_fg='#718096';
		}

		if ( 'active' === $state ) {
			$node = '<table class="dtb-progress-active-ring" role="presentation" border="0" cellpadding="0" cellspacing="0" align="center" width="58" height="58" style="width:58px;height:58px;border:3px solid #2255ee;border-radius:50%;border-collapse:separate;background-color:#071827;"><tr><td align="center" valign="middle"><table role="presentation" border="0" cellpadding="0" cellspacing="0" align="center"><tr><td class="dtb-progress-marker dtb-progress-marker-active" width="44" height="44" align="center" valign="middle" bgcolor="'.esc_attr($node_bg).'" style="width:44px;height:44px;border:2px solid '.esc_attr($node_border).';border-radius:50%;background-color:'.esc_attr($node_bg).';color:'.esc_attr($node_fg).';font-family:'.esc_attr($font).';font-size:20px;font-weight:800;line-height:40px;box-sizing:border-box;">'.$glyph.'</td></tr></table></td></tr></table>';
		} else {
			$node = '<table role="presentation" border="0" cellpadding="0" cellspacing="0" align="center"><tr><td class="dtb-progress-marker" width="54" height="54" align="center" valign="middle" bgcolor="'.esc_attr($node_bg).'" style="width:54px;height:54px;border:2px solid '.esc_attr($node_border).';border-radius:50%;background-color:'.esc_attr($node_bg).';color:'.esc_attr($node_fg).';font-family:'.esc_attr($font).';font-size:20px;font-weight:800;line-height:50px;box-sizing:border-box;">'.$glyph.'</td></tr></table>';
		}

		$milestone_cells .= '<td class="dtb-progress-step" width="18%" align="center" valign="middle" style="width:18%;padding:0;">'.$node.'</td>';
		if ( $i < $count - 1 ) {
			$next_state = (string) ( $steps[$i+1]['state'] ?? 'upcoming' );
			$filled = in_array( $state, [ 'done', 'active' ], true ) && in_array( $next_state, [ 'done', 'active' ], true );
			$rail_color = $filled ? '#2255ee' : '#7f8c99';
			$milestone_cells .= '<td class="dtb-progress-connector" width="23%" valign="middle" style="width:23%;padding:0;"><table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;"><tr><td class="dtb-progress-rail-segment" height="8" bgcolor="'.esc_attr($rail_color).'" style="height:8px;font-size:1px;line-height:1px;background-color:'.esc_attr($rail_color).';">&nbsp;</td></tr></table></td>';
		}

		$label_cells .= '<td class="dtb-progress-label-cell" width="'.esc_attr((string)(100/$count)).'%" align="center" valign="top" style="width:'.esc_attr((string)(100/$count)).'%;padding:10px 5px 0;">'
			.'<span class="dtb-progress-label" style="display:block;color:'.esc_attr($label_fg).';font-family:'.esc_attr($font).';font-size:13px;font-weight:750;line-height:17px;">'.esc_html($label).'</span>'
			.(''!==$detail?'<span class="dtb-progress-detail" style="display:block;margin-top:4px;color:'.esc_attr($detail_fg).';font-family:'.esc_attr($font).';font-size:11px;font-weight:400;line-height:15px;">'.esc_html($detail).'</span>':'')
			.'</td>';
	}

	return '<table class="dtb-v4-progress-bar" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="width:100%;border-collapse:collapse;">'
		.'<tr><td class="dtb-progress-track-wrap" style="padding:0 8px;">'
		.'<table class="dtb-progress-track" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="width:100%;table-layout:fixed;border-collapse:collapse;"><tr>'.$milestone_cells.'</tr></table>'
		.'</td></tr>'
		.'<tr><td style="padding:0;">'
		.'<table class="dtb-progress-labels" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="width:100%;table-layout:fixed;border-collapse:collapse;"><tr>'.$label_cells.'</tr></table>'
		.'</td></tr></table>';
}

function dtb_email_v4_progress_rows( array $steps ): string { return dtb_email_v4_progress_bar( $steps ); }

function dtb_email_v4_order_hero( $order, $email, array $options = [] ): string {
	if ( ! $order instanceof \WC_Order ) { return ''; }
	$id = is_object( $email ) && isset( $email->id ) ? (string) $email->id : (string) $email;
	$paid_detail = '';
	if ( $order->get_date_paid() ) {
		$paid_detail = wp_date( 'M j, Y · g:i A', $order->get_date_paid()->getTimestamp() );
	}
	$defaults = [
		'customer_processing_order'=>['title'=>__('Thanks for your order!','drywall-toolbox'),'body'=>($order->is_paid() ? __('Your payment is confirmed and your order is being prepared. We’ll send you another email when shipping information is available.','drywall-toolbox') : __('Your order is being processed. We’ll let you know when payment and shipping details are confirmed.','drywall-toolbox')),'steps'=>[[ 'label'=>($order->is_paid() ? __('Payment received','drywall-toolbox') : __('Payment pending','drywall-toolbox')),'detail'=>$paid_detail,'state'=>($order->is_paid() ? 'done' : 'warning') ],[ 'label'=>__('Being prepared','drywall-toolbox'),'detail'=>__('We’re packing your order','drywall-toolbox'),'state'=>($order->is_paid() ? 'active' : 'upcoming') ],[ 'label'=>__('On the way soon','drywall-toolbox'),'detail'=>__('Tracking details coming soon','drywall-toolbox'),'state'=>'upcoming' ]]],
		'customer_on_hold_order'=>['title'=>__('Your order is on hold.','drywall-toolbox'),'body'=>__('We have your order, but payment or order details still need to be confirmed before preparation can continue.','drywall-toolbox'),'steps'=>[[ 'label'=>__('Payment pending','drywall-toolbox'),'detail'=>__('Awaiting confirmation','drywall-toolbox'),'state'=>'warning' ],[ 'label'=>__('Being prepared','drywall-toolbox'),'detail'=>__('Starts after confirmation','drywall-toolbox'),'state'=>'upcoming' ],[ 'label'=>__('Shipping update','drywall-toolbox'),'detail'=>__('Tracking follows shipment','drywall-toolbox'),'state'=>'upcoming' ]]],
		'customer_completed_order'=>['title'=>__('Your order is complete.','drywall-toolbox'),'body'=>__('This order has been marked complete. Shipment and tracking updates are sent separately when fulfillment information is available.','drywall-toolbox'),'steps'=>[[ 'label'=>__('Payment received','drywall-toolbox'),'detail'=>$paid_detail,'state'=>'done' ],[ 'label'=>__('Prepared','drywall-toolbox'),'detail'=>__('Order preparation complete','drywall-toolbox'),'state'=>'done' ],[ 'label'=>__('Order complete','drywall-toolbox'),'detail'=>__('Order lifecycle complete','drywall-toolbox'),'state'=>'done' ]]],
		'customer_cancelled_order'=>['title'=>__('Your order was cancelled.','drywall-toolbox'),'body'=>__('This order has been cancelled. If you weren’t expecting this update, our support team can help.','drywall-toolbox'),'steps'=>[]],
		'customer_failed_order'=>['title'=>__('Payment needs attention.','drywall-toolbox'),'body'=>__('We couldn’t complete payment for this order. You can securely retry payment below.','drywall-toolbox'),'steps'=>[]],
		'customer_refunded_order'=>['title'=>__('Your refund has been updated.','drywall-toolbox'),'body'=>__('A refund update has been issued for this order. Details are shown below.','drywall-toolbox'),'steps'=>[]],
		'customer_invoice'=>['title'=>__('Your order details.','drywall-toolbox'),'body'=>__('Review the order details below. If payment is still due, use the secure payment action provided in this email.','drywall-toolbox'),'steps'=>[]],
		'customer_fulfillment_created'=>['title'=>__('Your order is on the way!','drywall-toolbox'),'body'=>__('Your shipment has been created from authoritative fulfillment information. Tracking details are included below when available.','drywall-toolbox'),'steps'=>[[ 'label'=>__('Payment received','drywall-toolbox'),'detail'=>$paid_detail,'state'=>'done' ],[ 'label'=>__('Prepared','drywall-toolbox'),'detail'=>__('Packed and ready','drywall-toolbox'),'state'=>'done' ],[ 'label'=>__('On the way','drywall-toolbox'),'detail'=>__('Tracking is available below','drywall-toolbox'),'state'=>'active' ]]],
		'customer_fulfillment_updated'=>['title'=>__('Your shipment has an update.','drywall-toolbox'),'body'=>__('We received new fulfillment information for your order. Updated shipment details are shown below.','drywall-toolbox'),'steps'=>[[ 'label'=>__('Payment received','drywall-toolbox'),'detail'=>$paid_detail,'state'=>'done' ],[ 'label'=>__('Prepared','drywall-toolbox'),'detail'=>__('Packed and ready','drywall-toolbox'),'state'=>'done' ],[ 'label'=>__('Shipment update','drywall-toolbox'),'detail'=>__('Latest tracking shown below','drywall-toolbox'),'state'=>'active' ]]],
	];
	$config = array_merge( $defaults[$id] ?? [ 'title'=>'','body'=>'','steps'=>[] ], $options );
	$font = dtb_email_v3_font();
	$progress = dtb_email_v4_progress_bar( (array) ( $config['steps'] ?? [] ) );
	$progress_row = '' !== $progress
		? '<tr><td class="dtb-v4-hero-progress" bgcolor="#f4f7fa" style="padding:26px 30px 27px;background-color:#f4f7fa;">'.$progress.'</td></tr>'
		: '';
	return '<table class="dtb-v4-order-intro" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#ffffff" style="width:100%;border-collapse:collapse;background-color:#ffffff;">'
		.'<tr><td class="dtb-v4-hero-copy" align="left" style="padding:34px 40px 30px;text-align:left;">'
		.'<p class="dtb-v4-order-number" style="margin:0 0 13px;color:#2255EE;font-family:'.esc_attr($font).';font-size:11px;font-weight:700;line-height:17px;letter-spacing:1.5px;text-transform:uppercase;">'.esc_html(sprintf(__('Order #%s','drywall-toolbox'),$order->get_order_number())).'</p>'
		.'<h1 class="dtb-v4-hero-title" style="margin:0 0 13px;color:#10213a;font-family:'.esc_attr($font).';font-size:32px;font-weight:750;line-height:40px;letter-spacing:-.85px;">'.esc_html((string)$config['title']).'</h1>'
		.'<p class="dtb-v4-hero-body" style="margin:0;color:#34445e;font-family:'.esc_attr($font).';font-size:16px;font-weight:400;line-height:25px;">'.esc_html((string)$config['body']).'</p>'
		.'</td></tr>'.$progress_row.'</table>';
}

/** Premium, on-hold specific order introduction and milestone stepper. */
function dtb_email_on_hold_order_intro( $order ): string {
	if ( ! $order instanceof \WC_Order ) { return ''; }
	$font = dtb_email_v3_font();
	$steps = [
		[ 'number' => '01', 'title' => __( 'Order received', 'drywall-toolbox' ), 'detail' => __( 'We’ll follow up if we need anything.', 'drywall-toolbox' ), 'current' => true ],
		[ 'number' => '02', 'title' => __( 'Getting ready', 'drywall-toolbox' ), 'detail' => __( 'We’ll move ahead as soon as we can.', 'drywall-toolbox' ), 'current' => false ],
		[ 'number' => '03', 'title' => __( 'Shipping update', 'drywall-toolbox' ), 'detail' => __( 'We’ll share tracking when it ships.', 'drywall-toolbox' ), 'current' => false ],
	];
	$track = '';
	$copy = '';
	foreach ( $steps as $index => $step ) {
		$is_current = $step['current'];
		$circle_bg = $is_current ? '#382810' : '#24384c';
		$circle_border = $is_current ? '#e5a638' : '#52677c';
		$circle_text = $is_current ? '#ffe0a5' : '#c6d2df';
		$node = '<table role="presentation" border="0" cellpadding="0" cellspacing="0" align="center" style="border-collapse:separate;"><tr><td class="dtb-onhold-step-marker'.( $is_current ? ' dtb-onhold-step-marker-current' : '' ).'" width="58" height="58" align="center" valign="middle" bgcolor="'.esc_attr( $circle_bg ).'" style="width:58px;height:58px;border:2px solid '.esc_attr( $circle_border ).';border-radius:50%;background-color:'.esc_attr( $circle_bg ).';color:'.esc_attr( $circle_text ).';font-family:'.esc_attr( $font ).';font-size:17px;font-weight:750;line-height:54px;box-sizing:border-box;">'.esc_html( $step['number'] ).'</td></tr></table>';
		$left_rail = $index > 0 ? '<td width="25%" valign="middle" style="width:25%;padding:0;"><table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0"><tr><td height="2" bgcolor="#53677a" style="height:2px;background-color:#53677a;font-size:1px;line-height:1px;">&nbsp;</td></tr></table></td>' : '<td width="25%" style="width:25%;padding:0;"></td>';
		$right_rail = $index < 2 ? '<td width="25%" valign="middle" style="width:25%;padding:0;"><table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0"><tr><td height="2" bgcolor="#53677a" style="height:2px;background-color:#53677a;font-size:1px;line-height:1px;">&nbsp;</td></tr></table></td>' : '<td width="25%" style="width:25%;padding:0;"></td>';
		$track .= '<td class="dtb-onhold-step-track-cell" width="33.33%" align="center" valign="middle" style="width:33.33%;padding:0;"><table class="dtb-onhold-step-track-inner" role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0" style="width:100%;table-layout:fixed;border-collapse:collapse;"><tr>'.$left_rail.'<td width="58" align="center" valign="middle" style="width:58px;padding:0;">'.$node.'</td>'.$right_rail.'</tr></table></td>';
		$copy .= '<td class="dtb-onhold-step-copy" width="33.33%" align="center" valign="top" style="width:33.33%;padding:15px 8px 0;font-family:'.esc_attr( $font ).';">'
			. '<p class="dtb-onhold-step-title" style="margin:0;color:#f4f7fb;font-size:14px;font-weight:700;line-height:19px;">'.esc_html( $step['title'] ).'</p>'
			. '<p class="dtb-onhold-step-detail" style="margin:7px 0 0;color:#bdc9d6;font-size:11px;font-weight:400;line-height:16px;">'.esc_html( $step['detail'] ).'</p></td>';
	}
	$number = sprintf( __( 'Order #%s', 'drywall-toolbox' ), $order->get_order_number() );
	return '<table class="dtb-onhold-intro" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#ffffff" style="width:100%;border-collapse:collapse;background-color:#ffffff;">'
		. '<tr><td class="dtb-onhold-hero-copy" style="padding:35px 40px 29px;font-family:'.esc_attr( $font ).';">'
		. '<p style="margin:0 0 12px;color:#2255ee;font-size:11px;font-weight:800;line-height:16px;letter-spacing:1.5px;text-transform:uppercase;">'.esc_html( $number ).'</p>'
		. '<h1 class="dtb-onhold-title" style="margin:0 0 12px;color:#10213a;font-family:'.esc_attr( $font ).';font-size:32px;font-weight:750;line-height:39px;letter-spacing:-.75px;">'.esc_html__( 'Your order is on hold.', 'drywall-toolbox' ).'</h1>'
		. '<p class="dtb-onhold-body" style="margin:0;color:#34445e;font-size:16px;font-weight:400;line-height:25px;">'.esc_html__( 'We’ve received your order and will be in touch if we need anything. Thanks for your patience!', 'drywall-toolbox' ).'</p>'
		. '</td></tr>'
		. '<tr><td class="dtb-onhold-panel" bgcolor="#0b1c2d" style="padding:25px 28px 27px;background-color:#0b1c2d;">'
		. '<p style="margin:0 0 24px;color:#94b5ff;font-family:'.esc_attr( $font ).';font-size:10px;font-weight:800;line-height:15px;letter-spacing:1.55px;text-align:center;text-transform:uppercase;">'.esc_html__( 'What happens next', 'drywall-toolbox' ).'</p>'
		. '<table class="dtb-onhold-track" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="width:100%;table-layout:fixed;border-collapse:collapse;"><tr>'.$track.'</tr></table>'
		. '<table class="dtb-onhold-copy" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="width:100%;table-layout:fixed;border-collapse:collapse;"><tr>'.$copy.'</tr></table>'
		. '</td></tr></table>';
}

/**
 * Order confirmation masthead and compact identity/shipping overview.
 * Visual grouping only: WC_Order remains the source of all displayed values.
 * Never infers captured payment, shipment, or delivery from the email ID.
 */
function dtb_email_order_confirmation_intro( \WC_Order $order, bool $operator = false ): string {
	$font = dtb_email_v3_font();
	$paid = $order->is_paid();
	$title = $operator ? __( 'A new order is in.', 'drywall-toolbox' ) : __( 'Thanks for your order.', 'drywall-toolbox' );
	$copy = $operator
		? __( 'Review the order and confirm its payment status before fulfillment.', 'drywall-toolbox' )
		: ( $paid
			? __( 'Your order is confirmed and being prepared. We will send shipping details once available.', 'drywall-toolbox' )
			: __( 'We have received your order. You can review its status and payment details at any time.', 'drywall-toolbox' ) );
	$number = (string) $order->get_order_number();
	$reference = preg_match( '/^DTB-/i', $number ) ? $number : 'DTB-' . $number;
	$date = $order->get_date_created();
	$date_text = $date ? wc_format_datetime( $date, 'M j, Y' ) : '';
	$recipient = trim( (string) $order->get_formatted_shipping_full_name() );
	if ( '' === $recipient ) { $recipient = trim( (string) $order->get_formatted_billing_full_name() ); }
	$address = trim( (string) $order->get_formatted_shipping_address() );
	if ( '' === $address ) { $address = trim( (string) $order->get_formatted_billing_address() ); }
	$address = wp_kses( $address, [ 'br' => [], 'p' => [], 'span' => [ 'class' => [] ] ] );
	$status = wc_get_order_status_name( $order->get_status() );
	$summary = '<table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="width:100%;border-collapse:collapse;">'
		. '<tr><td class="dtb-confirm-summary-cell" width="48%" valign="top" style="width:48%;padding:0 14px 0 0;vertical-align:top;">'
		. '<p style="margin:0 0 10px;color:#2255ee;font:700 11px/17px '.esc_attr($font).';letter-spacing:1px;text-transform:uppercase;">'.esc_html__( 'Order summary', 'drywall-toolbox' ).'</p>'
		. '<p style="margin:0 0 6px;color:#071b45;font:700 15px/22px '.esc_attr($font).';">'.esc_html( $status ).'</p>'
		. '<p style="margin:0 0 8px;color:#64748b;font:400 12px/18px '.esc_attr($font).';">'.esc_html( $reference ).( $date_text ? ' &middot; '.esc_html( $date_text ) : '' ).'</p>'
		. '<p style="margin:0;color:#071b45;font:700 16px/22px '.esc_attr($font).';">'.wp_kses_post( $order->get_formatted_order_total() ).'</p></td>'
		. '<td class="dtb-confirm-summary-cell" width="52%" valign="top" style="width:52%;padding:0 0 0 14px;vertical-align:top;">'
		. '<p style="margin:0 0 10px;color:#2255ee;font:700 11px/17px '.esc_attr($font).';letter-spacing:1px;text-transform:uppercase;">'.esc_html__( 'Shipping address', 'drywall-toolbox' ).'</p>'
		. '<p style="margin:0 0 6px;color:#071b45;font:700 14px/20px '.esc_attr($font).';">'.esc_html($recipient).'</p>'
		. '<div style="color:#52627e;font:400 12px/19px '.esc_attr($font).';">'.$address.'</div>'
		. '</td></tr></table>';
	$tracking = ! $operator && function_exists( 'dtb_order_tracking_url' ) ? dtb_order_tracking_url( $order ) : '';
	$action = '';
	if ( '' !== $tracking ) {
		$action = '<table role="presentation" border="0" cellpadding="0" cellspacing="0" align="center" style="margin:23px auto 0;border-collapse:separate;">'
			. '<tr><td align="center" bgcolor="#2255ee" style="background:#2255ee;border-radius:7px;">'
			. '<a href="'.esc_url($tracking).'" style="display:inline-block;padding:14px 27px;font:700 14px/20px '.esc_attr($font).';color:#ffffff!important;text-decoration:none;">'
			.esc_html__( 'Track your order', 'drywall-toolbox' ).'</a></td></tr></table>'
			. '<p style="margin:11px 0 0;color:#64748b;text-align:center;font:400 12px/19px '.esc_attr($font).';">'
			.esc_html__( 'Shipping tracking will appear here when it becomes available.', 'drywall-toolbox' ).'</p>';
	}
	return '<table class="dtb-confirm-intro" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#ffffff" style="width:100%;border-collapse:collapse;background:#ffffff;">'
		. '<tr><td align="center" style="padding:38px 40px 33px;">'
		. '<p style="margin:0 0 12px;color:#2255EE;text-align:center;font:700 11px/17px '.esc_attr($font).';letter-spacing:1.35px;text-transform:uppercase;">'
		.esc_html( $operator ? __( 'Order notification', 'drywall-toolbox' ) : __( 'Order confirmation', 'drywall-toolbox' ) ).'</p>'
		. '<h1 style="margin:0;color:#10213a;text-align:center;font:750 33px/41px '.esc_attr($font).';letter-spacing:-.9px;">'.esc_html($title).'</h1>'
		. '<p style="margin:14px auto 0;max-width:475px;color:#34445e;text-align:center;font:400 16px/25px '.esc_attr($font).';">'.esc_html($copy).'</p>'
		. $action.'</td></tr>'
		. '<tr><td class="dtb-confirm-summary-outer" style="padding:0 38px 33px;">'
		. '<table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0" bgcolor="#f5f8ff" style="width:100%;border-collapse:separate;background:#f5f8ff;border:1px solid #dbe6f7;border-radius:12px;">'
		. '<tr><td style="padding:24px 23px;">'.$summary.'</td></tr></table>'
		. '</td></tr></table>';
}

function dtb_email_v3_processing_progress_rows(): string { return dtb_email_v4_progress_bar([[ 'label'=>__('Payment received','drywall-toolbox'),'state'=>'done' ],[ 'label'=>__('Being prepared','drywall-toolbox'),'state'=>'active' ],[ 'label'=>__('On the way soon','drywall-toolbox'),'state'=>'upcoming' ]]); }
function dtb_email_v3_processing_hero( $order ): string { return dtb_email_v4_order_hero($order,'customer_processing_order'); }
function dtb_email_v3_processing_progress(): string { return '<table role="presentation" width="100%"><tr><td>'.dtb_email_v3_processing_progress_rows().'</td></tr></table>'; }

function dtb_email_v3_card_open(string $title='',string $meta=''):string{
	$font=dtb_email_v3_font();$title=sanitize_text_field($title);$meta=sanitize_text_field($meta);$header='';
	if(''!==$title){$header='<table class="dtb-v3-card-heading" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%"><tr><td style="padding:0 0 14px;color:#10213a;font-family:'.esc_attr($font).';font-size:19px;font-weight:750;line-height:26px;letter-spacing:-.25px;">'.esc_html($title).'</td>'.(''!==$meta?'<td align="right" style="padding:0 0 14px;color:#78859d;font-family:'.esc_attr($font).';font-size:11px;line-height:17px;">'.esc_html($meta).'</td>':'').'</tr></table>';}
	return '<table class="dtb-v3-card" role="presentation" border="0" cellpadding="0" cellspacing="0" width="87%" align="center" bgcolor="#fff" style="width:87%;max-width:592px;margin:0 auto 22px;border-collapse:separate;border:1px solid #e1e8f2;border-radius:12px;background-color:#fff;"><tr><td class="dtb-v3-card-cell" style="padding:22px 23px 24px;">'.$header;
}
function dtb_email_v3_card_close():string{return '</td></tr></table>';}
function dtb_email_v3_primary_button(string $url,string $label):string{
	if ( '' === trim( $url ) || '' === trim( $label ) ) { return ''; }
	$font = dtb_email_v3_font();
	return '<table class="dtb-v4-action" role="presentation" border="0" cellpadding="0" cellspacing="0" width="87%" align="center" style="width:87%;max-width:592px;margin:17px auto 24px;border-collapse:collapse;"><tr><td align="center" bgcolor="#2255EE" style="background-color:#2255EE;border-radius:8px;padding:0;">'
		. '<a href="'.esc_url($url).'" style="display:block;padding:15px 22px;font-family:'.esc_attr($font).';font-size:15px;font-weight:700;line-height:21px;text-align:center;color:#ffffff!important;text-decoration:none;">'.esc_html($label).'</a>'
		. '</td></tr></table>';
}
function dtb_email_v3_support_panel(string $heading='',string $copy='',string $cta_label=''):string{
	$font=dtb_email_v3_font();$url=function_exists('dtb_email_support_url')?\dtb_email_support_url():home_url('/contact/');
	$heading=''!==$heading?$heading:__('Questions about your order?','drywall-toolbox');$copy=''!==$copy?$copy:__('Our support team is here to help.','drywall-toolbox');$cta_label=''!==$cta_label?$cta_label:__('Contact support','drywall-toolbox');
	return '<table class="dtb-v4-support" role="presentation" border="0" cellpadding="0" cellspacing="0" width="87%" align="center" style="width:87%;max-width:592px;margin:18px auto 22px;"><tr><td align="center" style="padding:0 22px;color:#10213a;font-family:'.esc_attr($font).';"><strong style="display:block;margin:0 0 6px;font-size:17px;font-weight:750;line-height:24px;letter-spacing:-.2px;">'.esc_html($heading).'</strong><span style="display:block;color:#52627e;font-size:14px;font-weight:400;line-height:22px;">'.esc_html($copy).' <a href="'.esc_url($url).'" style="color:#2255EE;font-weight:650;text-decoration:none;">'.esc_html($cta_label).'</a>.</span></td></tr></table>';
}


/** Contextual lifecycle identity panel; never equates order completion with delivery. */
function dtb_email_lifecycle_panel( \WC_Order $order, string $kind, $fulfillment = null ): string {
	$font = dtb_email_v3_font();
	$shipment = 'shipment' === $kind || 'shipment_update' === $kind;
	$eyebrow = $shipment ? __( 'Shipment details', 'drywall-toolbox' ) : __( 'Order summary', 'drywall-toolbox' );
	$label = $shipment ? __( 'Shipment activity', 'drywall-toolbox' ) : __( 'Order status', 'drywall-toolbox' );
	$status = wc_get_order_status_name( $order->get_status() );
	$info = '';
	if ( $shipment && is_object( $fulfillment ) && method_exists( $fulfillment, 'get_date_deleted' ) && null === $fulfillment->get_date_deleted() ) {
		$carrier = method_exists( $fulfillment, 'get_shipment_provider' ) ? (string) $fulfillment->get_shipment_provider() : '';
		$number = method_exists( $fulfillment, 'get_tracking_number' ) ? (string) $fulfillment->get_tracking_number() : '';
		if ( $carrier ) { $info .= '<p style="margin:6px 0 0;color:#52627e;">'.esc_html__( 'Carrier:', 'drywall-toolbox' ).' '.esc_html( $carrier ).'</p>'; }
		if ( $number ) { $info .= '<p style="margin:6px 0 0;color:#52627e;">'.esc_html__( 'Tracking:', 'drywall-toolbox' ).' '.esc_html( $number ).'</p>'; }
	}
	$note = $shipment ? __( 'Carrier updates appear when your shipment starts moving.', 'drywall-toolbox' ) : __( 'Completed is an order status and does not confirm carrier delivery.', 'drywall-toolbox' );
	return '<table class="dtb-v4-fulfillment" role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" align="center" style="width:100%;max-width:none;margin:0 auto 23px;border-collapse:separate;background:#f4f7fa;border:1px solid #e3e8f0;border-radius:14px;">'
		.'<tr><td style="padding:21px 23px;font-family:'.esc_attr($font).';">'
		.'<p style="margin:0 0 9px;color:#2255ee;font-size:10px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;">'.esc_html($eyebrow).'</p>'
		.'<p style="margin:0;color:#071b45;font-size:15px;font-weight:700;line-height:22px;">'.esc_html($label).': '.esc_html($status).'</p>'.$info
		.'<p style="margin:10px 0 0;color:#64748b;font-size:12px;line-height:19px;">'.esc_html($note).'</p>'
		.'</td></tr></table>';
}
