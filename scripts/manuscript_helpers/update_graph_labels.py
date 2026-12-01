"""
Update cluster graph HTML files to have readable labels like reference paper
"""
import re
import os

def update_html_labels(html_path):
    """Update node labels and font settings for better readability"""

    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Update font settings for all nodes - make text larger and more readable
    # Change font color to black and increase size
    content = re.sub(
        r'"font": \{"color": "black"\}',
        '"font": {"color": "black", "size": 14, "face": "arial", "strokeWidth": 2, "strokeColor": "white"}',
        content
    )

    # Update matrix nodes (size 20) - make labels bigger
    # Keep original label format but ensure readability

    # Update options to show labels better
    old_options = '''"interaction": {
        "dragNodes": true,
        "hideEdgesOnDrag": false,
        "hideNodesOnDrag": false
    }'''

    new_options = '''"interaction": {
        "dragNodes": true,
        "hideEdgesOnDrag": false,
        "hideNodesOnDrag": false
    },
    "nodes": {
        "font": {
            "size": 12,
            "face": "arial",
            "strokeWidth": 3,
            "strokeColor": "white"
        }
    }'''

    content = content.replace(old_options, new_options)

    # Disable the config panel (physics controls)
    content = content.replace(
        '"configure": {\n        "enabled": true,',
        '"configure": {\n        "enabled": false,'
    )

    # Remove the config div display
    content = content.replace(
        '<div id="config"></div>',
        '<div id="config" style="display:none;"></div>'
    )

    # Make network height larger
    content = content.replace(
        'height: 800px;',
        'height: 900px;'
    )

    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"Updated: {html_path}")

def main():
    base_path = "/Users/berfinkaracay/Desktop/Thesis/phase1/output"

    # Create backup and update
    for cluster in ['C1', 'C2', 'C3', 'C4']:
        html_file = f"cluster_{cluster}_graph.html"
        html_path = os.path.join(base_path, html_file)

        if os.path.exists(html_path):
            # Create backup
            backup_path = html_path.replace('.html', '_backup.html')
            if not os.path.exists(backup_path):
                with open(html_path, 'r') as f:
                    backup_content = f.read()
                with open(backup_path, 'w') as f:
                    f.write(backup_content)
                print(f"Backup created: {backup_path}")

            update_html_labels(html_path)

if __name__ == "__main__":
    main()
