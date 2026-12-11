import React from "react";
import { Composition, Folder } from "remotion";
import { AIModelLaunchFilm, defaultAIModelLaunchFilmProps } from "./01-industry-films/R121-AIModelLaunchFilm";
import { SaaSPerfAd, defaultSaaSPerfAdProps } from "./01-industry-films/R122-SaaSPerfAd";
import { DevToolRelease, defaultDevToolReleaseProps } from "./01-industry-films/R123-DevToolRelease";
import { BiotechExplainer, defaultBiotechExplainerProps } from "./01-industry-films/R124-BiotechExplainer";
import { EVLaunchFilm, defaultEVLaunchFilmProps } from "./01-industry-films/R125-EVLaunchFilm";
import { HardwareShowcase, defaultHardwareShowcaseProps } from "./01-industry-films/R126-HardwareShowcase";
import { CafeMoodReel, defaultCafeMoodReelProps } from "./01-industry-films/R127-CafeMoodReel";
import { SkincareIngredientReel, defaultSkincareIngredientReelProps } from "./01-industry-films/R128-SkincareIngredientReel";
import { LuxuryHorologyFilm, defaultLuxuryHorologyFilmProps } from "./01-industry-films/R129-LuxuryHorologyFilm";
import { FinanceOutlookVideo, defaultFinanceOutlookVideoProps } from "./01-industry-films/R130-FinanceOutlookVideo";
import { CoursePromoReel, defaultCoursePromoReelProps } from "./01-industry-films/R131-CoursePromoReel";
import { ArchMonographFilm, defaultArchMonographFilmProps } from "./01-industry-films/R132-ArchMonographFilm";
import { TravelResortReel, defaultTravelResortReelProps } from "./01-industry-films/R133-TravelResortReel";
import { SportKineticAd, defaultSportKineticAdProps } from "./01-industry-films/R134-SportKineticAd";
import { EsportsSeasonTeaser, defaultEsportsSeasonTeaserProps } from "./01-industry-films/R135-EsportsSeasonTeaser";
import { FestivalLineupReel, defaultFestivalLineupReelProps } from "./01-industry-films/R136-FestivalLineupReel";
import { PodcastTrailer, defaultPodcastTrailerProps } from "./01-industry-films/R137-PodcastTrailer";
import { FoodLaunchShorts, defaultFoodLaunchShortsProps } from "./01-industry-films/R138-FoodLaunchShorts";
import { LogisticsExplainer, defaultLogisticsExplainerProps } from "./01-industry-films/R139-LogisticsExplainer";
import { ESGImpactFilm, defaultESGImpactFilmProps } from "./01-industry-films/R140-ESGImpactFilm";
import { ConsultingBrandFilm, defaultConsultingBrandFilmProps } from "./01-industry-films/R141-ConsultingBrandFilm";
import { PetBrandReel, defaultPetBrandReelProps } from "./01-industry-films/R142-PetBrandReel";
import { ExhibitionInviteVideo, defaultExhibitionInviteVideoProps } from "./01-industry-films/R143-ExhibitionInviteVideo";
import { HiringBrandFilm, defaultHiringBrandFilmProps } from "./01-industry-films/R144-HiringBrandFilm";
import { HackathonRecap, defaultHackathonRecapProps } from "./01-industry-films/R145-HackathonRecap";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Folder name="01-Industry-Films-R121-R145">
        <Composition
          id="R121-AIModelLaunchFilm"
          component={AIModelLaunchFilm}
          durationInFrames={1350}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultAIModelLaunchFilmProps}
        />
        <Composition
          id="R122-SaaSPerfAd"
          component={SaaSPerfAd}
          durationInFrames={900}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultSaaSPerfAdProps}
        />
        <Composition
          id="R122-SaaSPerfAd-16x9"
          component={SaaSPerfAd}
          durationInFrames={900}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={{ ...defaultSaaSPerfAdProps, variant: "16:9" }}
        />
        <Composition
          id="R123-DevToolRelease"
          component={DevToolRelease}
          durationInFrames={900}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultDevToolReleaseProps}
        />
        <Composition
          id="R124-BiotechExplainer"
          component={BiotechExplainer}
          durationInFrames={1350}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultBiotechExplainerProps}
        />
        <Composition
          id="R125-EVLaunchFilm"
          component={EVLaunchFilm}
          durationInFrames={1350}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultEVLaunchFilmProps}
        />
        <Composition
          id="R126-HardwareShowcase"
          component={HardwareShowcase}
          durationInFrames={900}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultHardwareShowcaseProps}
        />
        <Composition
          id="R127-CafeMoodReel"
          component={CafeMoodReel}
          durationInFrames={600}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultCafeMoodReelProps}
        />
        <Composition
          id="R128-SkincareIngredientReel"
          component={SkincareIngredientReel}
          durationInFrames={750}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultSkincareIngredientReelProps}
        />
        <Composition
          id="R129-LuxuryHorologyFilm"
          component={LuxuryHorologyFilm}
          durationInFrames={900}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultLuxuryHorologyFilmProps}
        />
        <Composition
          id="R130-FinanceOutlookVideo"
          component={FinanceOutlookVideo}
          durationInFrames={1350}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultFinanceOutlookVideoProps}
        />
        <Composition
          id="R131-CoursePromoReel"
          component={CoursePromoReel}
          durationInFrames={900}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultCoursePromoReelProps}
        />
        <Composition
          id="R132-ArchMonographFilm"
          component={ArchMonographFilm}
          durationInFrames={1350}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultArchMonographFilmProps}
        />
        <Composition
          id="R133-TravelResortReel"
          component={TravelResortReel}
          durationInFrames={900}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultTravelResortReelProps}
        />
        <Composition
          id="R134-SportKineticAd"
          component={SportKineticAd}
          durationInFrames={600}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultSportKineticAdProps}
        />
        <Composition
          id="R135-EsportsSeasonTeaser"
          component={EsportsSeasonTeaser}
          durationInFrames={900}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultEsportsSeasonTeaserProps}
        />
        <Composition
          id="R136-FestivalLineupReel"
          component={FestivalLineupReel}
          durationInFrames={750}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultFestivalLineupReelProps}
        />
        <Composition
          id="R137-PodcastTrailer"
          component={PodcastTrailer}
          durationInFrames={900}
          fps={30}
          width={1080}
          height={1080}
          defaultProps={defaultPodcastTrailerProps}
        />
        <Composition
          id="R137-PodcastTrailer-16x9"
          component={PodcastTrailer}
          durationInFrames={900}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={{ ...defaultPodcastTrailerProps, variant: "16:9" }}
        />
        <Composition
          id="R138-FoodLaunchShorts"
          component={FoodLaunchShorts}
          durationInFrames={450}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultFoodLaunchShortsProps}
        />
        <Composition
          id="R139-LogisticsExplainer"
          component={LogisticsExplainer}
          durationInFrames={1350}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultLogisticsExplainerProps}
        />
        <Composition
          id="R140-ESGImpactFilm"
          component={ESGImpactFilm}
          durationInFrames={1800}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultESGImpactFilmProps}
        />
        <Composition
          id="R141-ConsultingBrandFilm"
          component={ConsultingBrandFilm}
          durationInFrames={900}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultConsultingBrandFilmProps}
        />
        <Composition
          id="R142-PetBrandReel"
          component={PetBrandReel}
          durationInFrames={600}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultPetBrandReelProps}
        />
        <Composition
          id="R143-ExhibitionInviteVideo"
          component={ExhibitionInviteVideo}
          durationInFrames={600}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={defaultExhibitionInviteVideoProps}
        />
        <Composition
          id="R144-HiringBrandFilm"
          component={HiringBrandFilm}
          durationInFrames={1050}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultHiringBrandFilmProps}
        />
        <Composition
          id="R145-HackathonRecap"
          component={HackathonRecap}
          durationInFrames={1200}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={defaultHackathonRecapProps}
        />
      </Folder>
    </>
  );
};
