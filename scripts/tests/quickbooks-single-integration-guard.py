import pathlib,re,sys
root=pathlib.Path('drywalltoolbox/wp/wp-content/mu-plugins')
bad=[]
for p in root.rglob('*.php'):
 s=p.read_text(errors='ignore')
 for pat in [r"dtb_qbo_request\s*\(",r"dtb_qbo_sync_(order|refund)\s*\(",r"retry_quickbooks",r"enqueue_job\(\s*'dtb_(order|repair)_sync_quickbooks'",r"register_rest_route\([^)]*qbo",r"wp_ajax_dtb_qbo",r"DTB_QuickBooks\w+::",r"DTB_QBO_\w+::"]:
  if re.search(pat,s): bad.append((str(p),pat))
print('violations:',bad)
assert not bad
# bootstrap loads only NativeConnectorStatus for QB
b=(root/'dtb-integrations/bootstrap.php').read_text()
assert 'NativeConnectorStatus.php' in b and 'QuickBooksClient' not in b and 'QuickBooksOAuth' not in b
print('guard OK')
