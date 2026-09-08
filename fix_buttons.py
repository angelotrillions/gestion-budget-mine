import os
import re
import glob

svgs = {
    'Modifier': '<svg viewBox="0 0 24 24" fill="none" stroke="#0044C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg>',
    'Supprimer': '<svg viewBox="0 0 24 24" fill="none" stroke="#C71616" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>',
    'Activités': '<svg viewBox="0 0 24 24" fill="none" stroke="#C75916" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>',
    'Voir': '<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>',
    'Détails': '<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>',
    'Export PDF': '<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><text x="9" y="16" font-size="6" font-weight="bold" fill="#5900C7" stroke="none">PDF</text></svg>',
    'Voir Dépenses': '<svg viewBox="0 0 24 24" fill="none" stroke="#C75916" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="16"></line><line x1="8" y1="12" x2="16" y2="12"></line></svg>',
    'Demandes Ressources': '<svg viewBox="0 0 24 24" fill="none" stroke="#5900C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>'
}

vue_files = glob.glob('FRONTEND/src/views/**/*.vue', recursive=True)

for file_path in vue_files:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    def repl(m):
        full_match = m.group(0)
        title = m.group(1)
        if title in svgs and 'btn-icon' in full_match:
            open_tag_match = re.match(r'<button[^>]+>', full_match)
            if not open_tag_match: return full_match
            open_tag = open_tag_match.group(0)
            
            # Remove the color modifiers as the user requested NO BACKGROUND, ONLY ICON
            open_tag = re.sub(r'btn-(green|red|orange|purple|blue|danger)', '', open_tag)
            
            return open_tag + '\n' + svgs[title] + '\n</button>'
        return full_match

    new_content = re.sub(r'<button[^>]+title=\"([^\"]+)\"[^>]*>[\s\S]*?</button>', repl, content)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

print('Done replacing SVGs')
