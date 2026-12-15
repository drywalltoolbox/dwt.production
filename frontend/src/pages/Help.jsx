import { useLocation } from 'react-router-dom';
import HelpCenterHome from '../components/help/HelpCenterHome.jsx';
import HelpTopics from '../components/help/HelpTopics.jsx';
import HelpSearch from '../components/help/HelpSearch.jsx';
import HelpResourceLibrary from '../components/help/HelpResourceLibrary.jsx';
import HelpAutomaticTaperArticle from '../components/help/HelpAutomaticTaperArticle.jsx';
import HelpReplacementPartArticle from '../components/help/HelpReplacementPartArticle.jsx';
import HelpWordPressArticle from '../components/help/HelpWordPressArticle.jsx';
import '../styles/help.css';

export default function Help() {
  const { pathname, search } = useLocation();
  const path = pathname.replace(/\/+$/, '');
  const params = new URLSearchParams(search);
  if (path === '/help/guides') return <HelpResourceLibrary />;
  if (path === '/help/guides/automatic-taper-setup') return <HelpAutomaticTaperArticle />;
  if (path === '/help/guides/find-a-replacement-part') return <HelpReplacementPartArticle />;
  if (path.startsWith('/help/guides/')) return <HelpWordPressArticle />;
  if (path === '/help' && params.get('view') === 'search') return <HelpSearch />;
  if (path === '/help' && (params.get('view') === 'faqs' || params.has('category'))) return <HelpTopics />;
  return <HelpCenterHome />;
}
