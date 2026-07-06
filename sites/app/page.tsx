import { blockById } from "@/library";
import { blocks as cafe } from "@/templates/cafe";
import { blocks as restaurant } from "@/templates/restaurant";
import { blocks as resort } from "@/templates/resort";
import config from "@/site.config.json";
import type { SiteConfig } from "@/types";

const site = config as SiteConfig;
const templates = { cafe, restaurant, resort };

export default function Page() {
  const blockIds = site.blocks ?? templates[site.category] ?? templates.cafe;
  return (
    <main>
      {blockIds.map((id) => {
        const block = blockById[id];
        if (!block) throw new Error(`Unknown block id in template: ${id}`);
        const Block = block.component;
        return <Block key={id} slots={site.slots} />;
      })}
    </main>
  );
}
