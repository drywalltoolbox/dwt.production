import { Navigate, useLocation } from 'react-router-dom';
import HelpCenterHome from '../components/help/HelpCenterHome.jsx';
import HelpTopics from '../components/help/HelpTopics.jsx';
import HelpSearch from '../components/help/HelpSearch.jsx';
import ResourceCenter from '../components/help/ResourceCenter.jsx';
import ResourceCenterArticle from '../components/help/ResourceCenterArticle.jsx';
import '../styles/help.css';

export default function Help() {
  const { pathname, search } = useLocation();
  const path = pathname.replace(/\/+$/, '');
  const params = new URLSearchParams(search);
  if (path === '/resource-center') return <ResourceCenter />;
  if (path.startsWith('/resource-center/')) return <ResourceCenterArticle />;
  if (path === '/help/guides') return <Navigate to={'/resource-center/' + search} replace />;
  if (path.startsWith('/help/guides/')) return <Navigate to={path.replace('/help/guides/', '/resource-center/') + '/' + search} replace />;
  if (path === '/help' && params.get('view') === 'search') return <HelpSearch />;
  if (path === '/help' && (params.get('view') === 'faqs' || params.has('category'))) return <HelpTopics />;
  return <HelpCenterHome />;
}
