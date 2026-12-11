/**
 * R06 | Root.tsx — Multi-Aspect Composition Registry & Full 120-Module Studio Catalog
 */
import React from 'react';
import { Composition, Folder } from 'remotion';
import * as Slides from './slides';
import * as Promo from './promo';
import * as DataStory from './data-story';
import * as Social from './social';

const ASPECTS = [
  { key: '16x9', width: 1920, height: 1080 },
  { key: '9x16', width: 1080, height: 1920 },
  { key: '1x1', width: 1080, height: 1080 },
  { key: '4x5', width: 1080, height: 1350 },
] as const;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Folder name="00-MultiAspect-R06">
        {ASPECTS.map((a) => (
          <Composition
            key={a.key}
            id={`R16-SlideCover-${a.key}`}
            component={Slides.SlideCover}
            schema={Slides.SlideCoverSchema}
            defaultProps={Slides.SlideCoverSchema.parse({})}
            durationInFrames={150}
            fps={30}
            width={a.width}
            height={a.height}
          />
        ))}
      </Folder>

      <Folder name="02-Dynamic-PPT-R16-R35">
        <Composition id="R16-SlideCover" component={Slides.SlideCover} schema={Slides.SlideCoverSchema} defaultProps={Slides.SlideCoverSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R17-SlideSectionDivider" component={Slides.SlideSectionDivider} schema={Slides.SlideSectionDividerSchema} defaultProps={Slides.SlideSectionDividerSchema.parse({})} durationInFrames={105} fps={30} width={1920} height={1080} />
        <Composition id="R18-SlideAgenda" component={Slides.SlideAgenda} schema={Slides.SlideAgendaSchema} defaultProps={Slides.SlideAgendaSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R19-SlideMonumentalKPI" component={Slides.SlideMonumentalKPI} schema={Slides.SlideMonumentalKPISchema} defaultProps={Slides.SlideMonumentalKPISchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R20-SlideProblemSolution" component={Slides.SlideProblemSolution} schema={Slides.SlideProblemSolutionSchema} defaultProps={Slides.SlideProblemSolutionSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R21-SlideFeaturePillars" component={Slides.SlideFeaturePillars} schema={Slides.SlideFeaturePillarsSchema} defaultProps={Slides.SlideFeaturePillarsSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R22-SlideConsultingChart" component={Slides.SlideConsultingChart} schema={Slides.SlideConsultingChartSchema} defaultProps={Slides.SlideConsultingChartSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R23-SlideMarketPositioning" component={Slides.SlideMarketPositioning} schema={Slides.SlideMarketPositioningSchema} defaultProps={Slides.SlideMarketPositioningSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R24-SlideProductMockup" component={Slides.SlideProductMockup} schema={Slides.SlideProductMockupSchema} defaultProps={Slides.SlideProductMockupSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R25-SlideArchitectureFlow" component={Slides.SlideArchitectureFlow} schema={Slides.SlideArchitectureFlowSchema} defaultProps={Slides.SlideArchitectureFlowSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R26-SlideRoadmapTimeline" component={Slides.SlideRoadmapTimeline} schema={Slides.SlideRoadmapTimelineSchema} defaultProps={Slides.SlideRoadmapTimelineSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R27-SlideLogoWall" component={Slides.SlideLogoWall} schema={Slides.SlideLogoWallSchema} defaultProps={Slides.SlideLogoWallSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R28-SlideTeamGrid" component={Slides.SlideTeamGrid} schema={Slides.SlideTeamGridSchema} defaultProps={Slides.SlideTeamGridSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R29-SlidePricingTiers" component={Slides.SlidePricingTiers} schema={Slides.SlidePricingTiersSchema} defaultProps={Slides.SlidePricingTiersSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R30-SlideFinancialBridge" component={Slides.SlideFinancialBridge} schema={Slides.SlideFinancialBridgeSchema} defaultProps={Slides.SlideFinancialBridgeSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R31-SlideFrameworkMatrix" component={Slides.SlideFrameworkMatrix} schema={Slides.SlideFrameworkMatrixSchema} defaultProps={Slides.SlideFrameworkMatrixSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R32-SlideCaseStudy" component={Slides.SlideCaseStudy} schema={Slides.SlideCaseStudySchema} defaultProps={Slides.SlideCaseStudySchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R33-SlideWithPresenterPiP" component={Slides.SlideWithPresenterPiP} schema={Slides.SlideWithPresenterPiPSchema} defaultProps={Slides.SlideWithPresenterPiPSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R34-AutoNarratedDeck" component={Slides.AutoNarratedDeck} schema={Slides.AutoNarratedDeckSchema} defaultProps={Slides.AutoNarratedDeckSchema.parse({})} durationInFrames={360} fps={30} width={1920} height={1080} />
        <Composition id="R35-SlideClosing" component={Slides.SlideClosing} schema={Slides.SlideClosingSchema} defaultProps={Slides.SlideClosingSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
      </Folder>

      <Folder name="03-Product-Promo-R36-R55">
        <Composition id="R36-FlagshipLaunchFilm" component={Promo.FlagshipLaunchFilm} schema={Promo.FlagshipLaunchFilmSchema} defaultProps={Promo.FlagshipLaunchFilmSchema.parse({})} durationInFrames={600} fps={30} width={1920} height={1080} />
        <Composition id="R37-LinearSpeedPromo" component={Promo.LinearSpeedPromo} schema={Promo.LinearSpeedPromoSchema} defaultProps={Promo.LinearSpeedPromoSchema.parse({})} durationInFrames={225} fps={30} width={1920} height={1080} />
        <Composition id="R38-AIAgentDemoFilm" component={Promo.AIAgentDemoFilm} schema={Promo.AIAgentDemoFilmSchema} defaultProps={Promo.AIAgentDemoFilmSchema.parse({})} durationInFrames={180} fps={30} width={1920} height={1080} />
        <Composition id="R39-DevCLIMagicMove" component={Promo.DevCLIMagicMove} schema={Promo.DevCLIMagicMoveSchema} defaultProps={Promo.DevCLIMagicMoveSchema.parse({})} durationInFrames={180} fps={30} width={1920} height={1080} />
        <Composition id="R40-App3DShowcase" component={Promo.App3DShowcase} schema={Promo.App3DShowcaseSchema} defaultProps={Promo.App3DShowcaseSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R41-SaaSDashboardZoom" component={Promo.SaaSDashboardZoom} schema={Promo.SaaSDashboardZoomSchema} defaultProps={Promo.SaaSDashboardZoomSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R42-BeforeAfterSlider" component={Promo.BeforeAfterSlider} schema={Promo.BeforeAfterSliderSchema} defaultProps={Promo.BeforeAfterSliderSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R43-Exploded3DArchitecture" component={Promo.Exploded3DArchitecture} schema={Promo.Exploded3DArchitectureSchema} defaultProps={Promo.Exploded3DArchitectureSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R44-WebsiteShowcaseReel" component={Promo.WebsiteShowcaseReel} schema={Promo.WebsiteShowcaseReelSchema} defaultProps={Promo.WebsiteShowcaseReelSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R45-ConsumerLifestyleFilm" component={Promo.ConsumerLifestyleFilm} schema={Promo.ConsumerLifestyleFilmSchema} defaultProps={Promo.ConsumerLifestyleFilmSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
        <Composition id="R46-DarkLuxuryStillLife" component={Promo.DarkLuxuryStillLife} schema={Promo.DarkLuxuryStillLifeSchema} defaultProps={Promo.DarkLuxuryStillLifeSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R47-BentoFeatureMatrix" component={Promo.BentoFeatureMatrix} schema={Promo.BentoFeatureMatrixSchema} defaultProps={Promo.BentoFeatureMatrixSchema.parse({})} durationInFrames={180} fps={30} width={1920} height={1080} />
        <Composition id="R48-EcommerceFlashPromo" component={Promo.EcommerceFlashPromo} schema={Promo.EcommerceFlashPromoSchema} defaultProps={Promo.EcommerceFlashPromoSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
        <Composition id="R49-ChangelogVerticalReel" component={Promo.ChangelogVerticalReel} schema={Promo.ChangelogVerticalReelSchema} defaultProps={Promo.ChangelogVerticalReelSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
        <Composition id="R50-GitHubReleaseFilm" component={Promo.GitHubReleaseFilm} schema={Promo.GitHubReleaseFilmSchema} defaultProps={Promo.GitHubReleaseFilmSchema.parse({})} durationInFrames={180} fps={30} width={1920} height={1080} />
        <Composition id="R51-BrandLogoStinger" component={Promo.BrandLogoStinger} schema={Promo.BrandLogoStingerSchema} defaultProps={Promo.BrandLogoStingerSchema.parse({})} durationInFrames={90} fps={30} width={1920} height={1080} />
        <Composition id="R52-TeaserCountdownFilm" component={Promo.TeaserCountdownFilm} schema={Promo.TeaserCountdownFilmSchema} defaultProps={Promo.TeaserCountdownFilmSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R53-BauhausFlashSale" component={Promo.BauhausFlashSale} schema={Promo.BauhausFlashSaleSchema} defaultProps={Promo.BauhausFlashSaleSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1080} />
        <Composition id="R54-TestimonialWallReel" component={Promo.TestimonialWallReel} schema={Promo.TestimonialWallReelSchema} defaultProps={Promo.TestimonialWallReelSchema.parse({})} durationInFrames={180} fps={30} width={1920} height={1080} />
        <Composition id="R55-IntegrationsHubFilm" component={Promo.IntegrationsHubFilm} schema={Promo.IntegrationsHubFilmSchema} defaultProps={Promo.IntegrationsHubFilmSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
      </Folder>

      <Folder name="04-Data-Story-R56-R80">
        <Composition id="R56-KineticWordSlam" component={DataStory.KineticWordSlam} schema={DataStory.KineticWordSlamSchema} defaultProps={DataStory.KineticWordSlamSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R57-MaskSlideTitle" component={DataStory.MaskSlideTitle} schema={DataStory.MaskSlideTitleSchema} defaultProps={DataStory.MaskSlideTitleSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R58-TrackingSqueeze" component={DataStory.TrackingSqueeze} schema={DataStory.TrackingSqueezeSchema} defaultProps={DataStory.TrackingSqueezeSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R59-OutlineFillMarquee" component={DataStory.OutlineFillMarquee} schema={DataStory.OutlineFillMarqueeSchema} defaultProps={DataStory.OutlineFillMarqueeSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R60-SplitFlapText" component={DataStory.SplitFlapText} schema={DataStory.SplitFlapTextSchema} defaultProps={DataStory.SplitFlapTextSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R61-ScrambleText" component={DataStory.ScrambleText} schema={DataStory.ScrambleTextSchema} defaultProps={DataStory.ScrambleTextSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R62-BrushDrawReveal" component={DataStory.BrushDrawReveal} schema={DataStory.BrushDrawRevealSchema} defaultProps={DataStory.BrushDrawRevealSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R63-EasternSealTitle" component={DataStory.EasternSealTitle} schema={DataStory.EasternSealTitleSchema} defaultProps={DataStory.EasternSealTitleSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R64-NewspaperFlash" component={DataStory.NewspaperFlash} schema={DataStory.NewspaperFlashSchema} defaultProps={DataStory.NewspaperFlashSchema.parse({})} durationInFrames={120} fps={30} width={1920} height={1080} />
        <Composition id="R65-WrappedYearReview" component={DataStory.WrappedYearReview} schema={DataStory.WrappedYearReviewSchema} defaultProps={DataStory.WrappedYearReviewSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
        <Composition id="R66-BarChartRace" component={DataStory.BarChartRace} schema={DataStory.BarChartRaceSchema} defaultProps={DataStory.BarChartRaceSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R67-AnimatedLineArea" component={DataStory.AnimatedLineArea} schema={DataStory.AnimatedLineAreaSchema} defaultProps={DataStory.AnimatedLineAreaSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R68-AnimatedBubbleMatrix" component={DataStory.AnimatedBubbleMatrix} schema={DataStory.AnimatedBubbleMatrixSchema} defaultProps={DataStory.AnimatedBubbleMatrixSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R69-GeoFlightMap" component={DataStory.GeoFlightMap} schema={DataStory.GeoFlightMapSchema} defaultProps={DataStory.GeoFlightMapSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R70-AnimatedSankey" component={DataStory.AnimatedSankey} schema={DataStory.AnimatedSankeySchema} defaultProps={DataStory.AnimatedSankeySchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R71-RadialBloomChart" component={DataStory.RadialBloomChart} schema={DataStory.RadialBloomChartSchema} defaultProps={DataStory.RadialBloomChartSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R72-CandlestickReplay" component={DataStory.CandlestickReplay} schema={DataStory.CandlestickReplaySchema} defaultProps={DataStory.CandlestickReplaySchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R73-ScienceDualAxis" component={DataStory.ScienceDualAxis} schema={DataStory.ScienceDualAxisSchema} defaultProps={DataStory.ScienceDualAxisSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R74-FunnelReveal" component={DataStory.FunnelReveal} schema={DataStory.FunnelRevealSchema} defaultProps={DataStory.FunnelRevealSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R75-ForestPlotMotion" component={DataStory.ForestPlotMotion} schema={DataStory.ForestPlotMotionSchema} defaultProps={DataStory.ForestPlotMotionSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R76-LLMBenchmarkReel" component={DataStory.LLMBenchmarkReel} schema={DataStory.LLMBenchmarkReelSchema} defaultProps={DataStory.LLMBenchmarkReelSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R77-HeatmapCalendarMotion" component={DataStory.HeatmapCalendarMotion} schema={DataStory.HeatmapCalendarMotionSchema} defaultProps={DataStory.HeatmapCalendarMotionSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R78-PackedBubbleCloud" component={DataStory.PackedBubbleCloud} schema={DataStory.PackedBubbleCloudSchema} defaultProps={DataStory.PackedBubbleCloudSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R79-AnimatedTreeDiagram" component={DataStory.AnimatedTreeDiagram} schema={DataStory.AnimatedTreeDiagramSchema} defaultProps={DataStory.AnimatedTreeDiagramSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R80-VerticalInfographicPan" component={DataStory.VerticalInfographicPan} schema={DataStory.VerticalInfographicPanSchema} defaultProps={DataStory.VerticalInfographicPanSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
      </Folder>

      <Folder name="05-Social-Creative-R81-R100">
        <Composition id="R81-DouyinHookKnowledge" component={Social.DouyinHookKnowledge} schema={Social.DouyinHookKnowledgeSchema} defaultProps={Social.DouyinHookKnowledgeSchema.parse({})} durationInFrames={180} fps={30} width={1080} height={1920} />
        <Composition id="R82-PodcastWaveformQuote" component={Social.PodcastWaveformQuote} schema={Social.PodcastWaveformQuoteSchema} defaultProps={Social.PodcastWaveformQuoteSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1080} />
        <Composition id="R83-ChannelIntro5s" component={Social.ChannelIntro5s} schema={Social.ChannelIntro5sSchema} defaultProps={Social.ChannelIntro5sSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R84-ChapterBumper" component={Social.ChapterBumper} schema={Social.ChapterBumperSchema} defaultProps={Social.ChapterBumperSchema.parse({})} durationInFrames={75} fps={30} width={1920} height={1080} />
        <Composition id="R85-EndScreenOutro" component={Social.EndScreenOutro} schema={Social.EndScreenOutroSchema} defaultProps={Social.EndScreenOutroSchema.parse({})} durationInFrames={300} fps={30} width={1920} height={1080} />
        <Composition id="R86-ArchParallaxDoc" component={Social.ArchParallaxDoc} schema={Social.ArchParallaxDocSchema} defaultProps={Social.ArchParallaxDocSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R87-DynamicSplitScreen" component={Social.DynamicSplitScreen} schema={Social.DynamicSplitScreenSchema} defaultProps={Social.DynamicSplitScreenSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R88-ChatBubbleDialogue" component={Social.ChatBubbleDialogue} schema={Social.ChatBubbleDialogueSchema} defaultProps={Social.ChatBubbleDialogueSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
        <Composition id="R89-DailyQuoteReel" component={Social.DailyQuoteReel} schema={Social.DailyQuoteReelSchema} defaultProps={Social.DailyQuoteReelSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
        <Composition id="R90-SolarTermInkFilm" component={Social.SolarTermInkFilm} schema={Social.SolarTermInkFilmSchema} defaultProps={Social.SolarTermInkFilmSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1920} />
        <Composition id="R91-RetroOS9Popup" component={Social.RetroOS9Popup} schema={Social.RetroOS9PopupSchema} defaultProps={Social.RetroOS9PopupSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R92-CyberHUDStartup" component={Social.CyberHUDStartup} schema={Social.CyberHUDStartupSchema} defaultProps={Social.CyberHUDStartupSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R93-Y2KChromeIntro" component={Social.Y2KChromeIntro} schema={Social.Y2KChromeIntroSchema} defaultProps={Social.Y2KChromeIntroSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R94-BauhausLoop" component={Social.BauhausLoop} schema={Social.BauhausLoopSchema} defaultProps={Social.BauhausLoopSchema.parse({})} durationInFrames={180} fps={30} width={1080} height={1080} />
        <Composition id="R95-RisoStopMotion12fps" component={Social.RisoStopMotion12fps} schema={Social.RisoStopMotion12fpsSchema} defaultProps={Social.RisoStopMotion12fpsSchema.parse({})} durationInFrames={150} fps={30} width={1080} height={1080} />
        <Composition id="R96-PixelRPGIntro" component={Social.PixelRPGIntro} schema={Social.PixelRPGIntroSchema} defaultProps={Social.PixelRPGIntroSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R97-Film35mmCountdown" component={Social.Film35mmCountdown} schema={Social.Film35mmCountdownSchema} defaultProps={Social.Film35mmCountdownSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R98-CADBlueprintDraw" component={Social.CADBlueprintDraw} schema={Social.CADBlueprintDrawSchema} defaultProps={Social.CADBlueprintDrawSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R99-OrigamiTriFold3D" component={Social.OrigamiTriFold3D} schema={Social.OrigamiTriFold3DSchema} defaultProps={Social.OrigamiTriFold3DSchema.parse({})} durationInFrames={150} fps={30} width={1920} height={1080} />
        <Composition id="R100-VinylRecordLyrics" component={Social.VinylRecordLyrics} schema={Social.VinylRecordLyricsSchema} defaultProps={Social.VinylRecordLyricsSchema.parse({})} durationInFrames={180} fps={30} width={1920} height={1080} />
      </Folder>
    </>
  );
};
