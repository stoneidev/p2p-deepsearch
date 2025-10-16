"""Publisher agent for output generation."""

import os
from datetime import datetime
from typing import Dict, Any
from pathlib import Path
from langchain_core.messages import HumanMessage
from config.settings import settings


class PublisherAgent:
    """Agent responsible for publishing reports in various formats."""
    
    def __init__(self):
        """Initialize the publisher agent."""
        self.output_dir = Path(settings.output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    async def publish_report(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Publish the final report.
        
        Args:
            state: Current research state
            
        Returns:
            Updated state with publication info
        """
        try:
            draft = state.get("draft", "")
            
            if not draft:
                return {
                    "messages": [HumanMessage(content="No report to publish")],
                    "next_action": "end",
                    "should_continue": False,
                }
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            industry_slug = state["industry"].replace(" ", "_").lower()
            base_filename = f"industry_report_{industry_slug}_{timestamp}"
            
            published_files = []
            
            # Save as Markdown
            if "markdown" in settings.output_formats:
                md_path = self.output_dir / f"{base_filename}.md"
                await self._save_markdown(md_path, draft, state)
                published_files.append(str(md_path))
                print(f"📄 Saved: {md_path}")
            
            # Save as PDF (requires reportlab)
            if "pdf" in settings.output_formats:
                try:
                    pdf_path = self.output_dir / f"{base_filename}.pdf"
                    await self._save_pdf(pdf_path, draft, state)
                    published_files.append(str(pdf_path))
                    print(f"📄 Saved: {pdf_path}")
                except Exception as e:
                    print(f"PDF generation skipped: {e}")
            
            # Save as DOCX (requires python-docx)
            if "docx" in settings.output_formats:
                try:
                    docx_path = self.output_dir / f"{base_filename}.docx"
                    await self._save_docx(docx_path, draft, state)
                    published_files.append(str(docx_path))
                    print(f"📄 Saved: {docx_path}")
                except Exception as e:
                    print(f"DOCX generation skipped: {e}")
            
            print(f"\n✅ Report published successfully!")
            print(f"📁 Output directory: {self.output_dir}")
            
            return {
                "final_report": draft,
                "messages": [
                    HumanMessage(
                        content=f"Report published to {len(published_files)} format(s)"
                    )
                ],
                "next_action": "end",
                "should_continue": False,
                "metadata": {
                    **state.get("metadata", {}),
                    "published_files": published_files,
                    "publication_date": datetime.now().isoformat(),
                }
            }
            
        except Exception as e:
            print(f"Publishing error: {e}")
            return {
                "messages": [HumanMessage(content=f"Publishing error: {str(e)}")],
                "next_action": "end",
                "should_continue": False,
            }
    
    async def _save_markdown(self, path: Path, content: str, state: Dict[str, Any]):
        """Save report as Markdown."""
        with open(path, "w", encoding="utf-8") as f:
            # Add metadata header
            f.write(f"# {state['task']}\n\n")
            f.write(f"**Industry:** {state['industry']}\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")
            f.write(content)
            
            # Add sources section
            sources = state.get("sources", [])
            if sources:
                f.write("\n\n---\n\n## References\n\n")
                for i, source in enumerate(sources, 1):
                    f.write(f"{i}. [{source['title']}]({source['url']})\n")
    
    async def _save_pdf(self, path: Path, content: str, state: Dict[str, Any]):
        """Save report as PDF."""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch
            import markdown2
            
            # Convert markdown to HTML
            html_content = markdown2.markdown(content)
            
            # Create PDF
            doc = SimpleDocTemplate(str(path), pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Add title
            title = Paragraph(f"<b>{state['task']}</b>", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 0.2 * inch))
            
            # Add metadata
            meta = Paragraph(
                f"Industry: {state['industry']}<br/>"
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                styles['Normal']
            )
            story.append(meta)
            story.append(Spacer(1, 0.3 * inch))
            
            # Add content (simplified - full HTML parsing would need more work)
            for line in content.split('\n'):
                if line.strip():
                    p = Paragraph(line, styles['Normal'])
                    story.append(p)
                    story.append(Spacer(1, 0.1 * inch))
            
            doc.build(story)
            
        except ImportError:
            print("reportlab not installed, skipping PDF generation")
            raise
    
    async def _save_docx(self, path: Path, content: str, state: Dict[str, Any]):
        """Save report as DOCX."""
        try:
            from docx import Document
            from docx.shared import Inches, Pt
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            
            doc = Document()
            
            # Add title
            title = doc.add_heading(state['task'], 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Add metadata
            doc.add_paragraph(f"Industry: {state['industry']}")
            doc.add_paragraph(
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
            doc.add_paragraph("")  # Blank line
            
            # Add content (simplified markdown parsing)
            for line in content.split('\n'):
                line = line.strip()
                if line.startswith('# '):
                    doc.add_heading(line[2:], level=1)
                elif line.startswith('## '):
                    doc.add_heading(line[3:], level=2)
                elif line.startswith('### '):
                    doc.add_heading(line[4:], level=3)
                elif line:
                    doc.add_paragraph(line)
            
            # Add sources
            sources = state.get("sources", [])
            if sources:
                doc.add_page_break()
                doc.add_heading("References", level=1)
                for i, source in enumerate(sources, 1):
                    doc.add_paragraph(
                        f"{i}. {source['title']} - {source['url']}",
                        style='List Number'
                    )
            
            doc.save(str(path))
            
        except ImportError:
            print("python-docx not installed, skipping DOCX generation")
            raise


# Global publisher instance
publisher_agent = PublisherAgent()