import '../../styles/drywall-stilts-buying-guide.css';

const GUIDE_SECTIONS = [
  {
    title: 'Start with the height range',
    paragraphs: [
      'Drywall stilts raise your working position so you can reach walls and ceilings while moving across a work area. The right pair starts with the height you need for the tasks you perform most often. Compare each model’s minimum and maximum working height with your intended work, and check that the adjustment range leaves room for a comfortable stance. A taller maximum is not automatically the best fit if most of your work is closer to the floor.',
      'The products listed here include multiple adjustable ranges. Review the selected model’s specifications and variation options before ordering; range names can differ even within the same product family. If you need more than one working height, check how that model adjusts and whether its available range covers the jobs you expect to handle.',
    ],
  },
  {
    title: 'Compare the frame and support design',
    paragraphs: [
      'Frame material and pole layout are useful comparison points. This category includes aluminum and magnesium options, as well as single- and double-side-pole designs on applicable models. Product families can differ in how the frame, foot platform, leg bands, straps, and adjustment hardware are configured. Use the product details to compare those features instead of assuming that two stilts with a similar height range fit or feel the same.',
      'Some models also include a foot system designed to articulate as you walk. If that feature matters for your workflow, confirm that it is listed for the exact model and material you are considering. The product cards link to individual model pages where available; those pages are the best place to check current specifications, price, and availability.',
    ],
  },
  {
    title: 'Check fit, adjustment, and the exact model',
    paragraphs: [
      'A useful comparison goes beyond maximum height. Review the manufacturer’s fit and adjustment instructions for the leg bands, side poles, footbed, and straps. Confirm that the selected model can be adjusted for the wearer and that the size range suits the intended work. Do not choose from a family name alone: related models may use different materials, adjustment ranges, or support features.',
      'Before use, assemble, adjust, inspect, and maintain stilts according to the exact manufacturer manual. Check the product listing and manual for model-specific load limits and operating requirements. Do not infer a safe load or operating procedure from another model in the same family.',
    ],
  },
  {
    title: 'Choose for the work you actually do',
    paragraphs: [
      'For occasional elevated work, compare the available height range and basic fit first. For frequent movement across a jobsite, give closer attention to the support layout, foot system, adjustment points, and comfort features documented for each model. If multiple people will share a pair, verify that its fit adjustments accommodate each intended user and follow the maker’s changeover instructions.',
      'Use the listings above to compare available drywall stilts, then open a product page to review its exact options. When replacing a worn component, identify the stilt model and part number before ordering; parts are not necessarily interchangeable across product families. If the listing does not answer a fit or compatibility question, contact our team with the model name and the work you need the stilts to support.',
    ],
  },
];

export default function DrywallStiltsBuyingGuide() {
  return (
    <section className="dtb-stilts-guide" aria-labelledby="dtb-stilts-guide-title">
      <div className="dtb-stilts-guide__heading">
        <p className="dtb-stilts-guide__eyebrow">Drywall stilts buying guide</p>
        <h2 id="dtb-stilts-guide-title">How to compare adjustable drywall stilts</h2>
        <p>
          Compare working height, frame design, fit, and model-specific instructions to find a pair
          suited to your drywall work.
        </p>
      </div>
      <div className="dtb-stilts-guide__sections">
        {GUIDE_SECTIONS.map(({ title, paragraphs }) => (
          <article key={title} className="dtb-stilts-guide__section">
            <h3>{title}</h3>
            {paragraphs.map((paragraph) => <p key={paragraph}>{paragraph}</p>)}
          </article>
        ))}
      </div>
      <p className="dtb-stilts-guide__note">
        Always follow the instructions and limits supplied by the manufacturer for your exact model.
      </p>
    </section>
  );
}
