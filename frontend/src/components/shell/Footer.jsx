import { Facebook, Instagram } from 'lucide-react';
import { Link } from 'react-router-dom';

import { DTB_LOGO_WHITE_URL, handleDtbLogoFallback } from '../../utils/dtbLogoAssets.js';
import '../../styles/storefront-footer-template.css';
import { useEditableComponent } from '../../designer/useEditableComponent.js';
import FOOTER_BACKGROUND_DESKTOP_URL from '../../generated/storefront-chrome/dtb-footer-background-desktop.webp';
import FOOTER_BACKGROUND_MOBILE_URL from '../../generated/storefront-chrome/dtb-footer-background-mobile.webp';

const FOOTER_GROUPS = [
  {
    title: 'Shop',
    links: [
      { label: 'All Products', to: '/products' },
      { label: 'Shop by Brand', to: '/products/brands' },
      { label: 'Parts', to: '/parts' },
    ],
  },
  {
    title: 'Tools & Services',
    links: [
      { label: 'Schematics', to: '/schematics' },
      { label: 'Repair Services', to: '/repairs' },
      { label: 'Repair Packages', to: '/repairs/packages' },
      { label: 'Project Calculators', to: '/calculators' },
    ],
  },
  {
    title: 'Customer Support',
    links: [
      { label: 'Help', to: '/help' },
      { label: 'Contact Us', to: '/contact' },
      { label: 'Shipping Information', to: '/shipping-policy' },
      { label: 'Return Policy', to: '/return-policy' },
      { label: 'Store Policies', to: '/policies' },
    ],
  },
  {
    title: 'My Account',
    links: [
      { label: 'Sign In', to: '/login' },
      { label: 'Account Dashboard', to: '/dashboard' },
      { label: 'Track My Order', to: '/dashboard?tab=orders' },
    ],
  },
];

const SOCIAL_LINKS = [
  { label: 'Instagram', href: 'https://www.instagram.com/drywalltoolbox', Icon: Instagram },
  { label: 'Facebook', href: 'https://www.facebook.com/Drywalltoolbox/', Icon: Facebook },
];

function FooterLinkGroup({ title, links }) {
  return (
    <section aria-labelledby={`footer-${title.toLowerCase().replace(/[^a-z]+/g, '-')}`}>
      <h2 id={`footer-${title.toLowerCase().replace(/[^a-z]+/g, '-')}`} className="dtb-footer-template__heading">
        {title}
      </h2>
      <ul className="dtb-footer-template__links">
        {links.map(({ label, to }) => (
          <li key={to}>
            <Link className="dtb-footer-template__link" to={to}>{label}</Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function Footer() {
  const { rootProps, getColorVar } = useEditableComponent('global-footer', 'footer-root');

  return (
    <footer
      {...rootProps}
      className="site-footer dtb-footer-template"
      style={{
        backgroundColor: getColorVar('background_color', undefined),
        '--dtb-footer-background-desktop': `url("${FOOTER_BACKGROUND_DESKTOP_URL}")`,
        '--dtb-footer-background-mobile': `url("${FOOTER_BACKGROUND_MOBILE_URL}")`,
      }}
    >
      <div className="dtb-footer-template__inner">
        <div className="dtb-footer-template__grid">
          <section className="dtb-footer-template__brand" aria-label="Drywall Toolbox">
            <div className="dtb-footer-template__identity">
              <Link to="/" aria-label="Drywall Toolbox home">
                <img className="dtb-footer-template__logo" src={DTB_LOGO_WHITE_URL} onError={handleDtbLogoFallback} alt="Drywall Toolbox" width="230" height="70" loading="lazy" decoding="async" />
              </Link>
              <nav className="dtb-footer-template__socials" aria-label="Social media">
                {SOCIAL_LINKS.map(({ label, href, Icon }) => (
                  <a
                    key={label}
                    className="dtb-footer-template__social"
                    href={href}
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label={label}
                  >
                    <Icon size={18} strokeWidth={1.9} aria-hidden="true" />
                  </a>
                ))}
              </nav>
            </div>
          </section>

          {FOOTER_GROUPS.map((group) => <FooterLinkGroup key={group.title} {...group} />)}
        </div>

        <div className="dtb-footer-template__bottom">
          <div>
            <p className="dtb-footer-template__copyright">© 2026 Drywall Toolbox. All rights reserved.</p>
            <nav className="dtb-footer-template__legal" aria-label="Legal">
              <Link className="dtb-footer-template__link" to="/privacy-policy/">Privacy</Link>
              <Link className="dtb-footer-template__link" to="/terms-of-service/">Terms</Link>
            </nav>
          </div>


        </div>
      </div>
    </footer>
  );
}
